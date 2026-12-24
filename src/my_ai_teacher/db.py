"""Single-source SQLite (WAL) persistence for my-ai-teacher.

Strictly separates Track A (stationary atomic FSRS-5 cards) from Track B
(constructive attempts, transfer checks, and refutational quizzes).
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from my_ai_teacher.fsrs import CardState, Rating, review_card as fsrs_review
from my_ai_teacher.gate import (
    VALID_STAGES,
    ValidationError,
    validate_concept_promotion,
    validate_dag,
    validate_quiz_item,
)

VALID_TOPIC_MODES = ("technical", "general", "exam_enem")
VALID_TRACKS = ("self_explain", "guided", "transfer", "quiz", "retest")
VALID_CONFIDENCES = ("guess", "unsure", "sure")
VALID_CHAT_ROLES = ("user", "tutor", "system")
VALID_SEARCH_TYPES = ("fact", "lesson", "chat", "attempt")
FTS_SCHEMA_VERSION = 1


def _build_fts_query(raw_query: str) -> str:
    """Convert arbitrary user text into a safe FTS5 MATCH query."""
    tokens = re.findall(r"[\w]+", raw_query or "", flags=re.UNICODE)
    if not tokens:
        return ""
    return " ".join(f'"{tok}"' for tok in tokens)


def default_db_path() -> Path:
    env_path = os.environ.get("MY_AI_TEACHER_DB")
    if env_path:
        return Path(env_path).expanduser()
    return Path.home() / ".local" / "share" / "my-ai-teacher" / "tutor.db"


def _utc_now(now: datetime | None = None) -> datetime:
    ts = now or datetime.now(timezone.utc)
    if ts.tzinfo is None:
        return ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc)


def _iso(dt: datetime | None) -> str | None:
    return dt.isoformat() if dt is not None else None


def _parse_iso(val: str | None) -> datetime | None:
    if not val:
        return None
    dt = datetime.fromisoformat(val)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS topics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    mode TEXT NOT NULL CHECK(mode IN ('technical', 'general', 'exam_enem')),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS facts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    source TEXT NOT NULL,
    claim TEXT NOT NULL,
    url_or_ref TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS concepts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    slug TEXT NOT NULL,
    title TEXT NOT NULL,
    stage TEXT NOT NULL DEFAULT 'unseen'
        CHECK(stage IN ('unseen', 'mapped', 'guided', 'transfer_1', 'mastered')),
    needs_review INTEGER NOT NULL DEFAULT 0,
    confusable_group TEXT NOT NULL DEFAULT '',
    auto_explain_streak INTEGER NOT NULL DEFAULT 0,
    retest_due_at TEXT,
    tutor_conversation_id TEXT NOT NULL DEFAULT '',
    counterintuitive INTEGER NOT NULL DEFAULT 0,
    ps_i_turns INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL,
    UNIQUE(topic_id, slug)
);

CREATE TABLE IF NOT EXISTS concept_prereqs (
    concept_id INTEGER NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
    prereq_id INTEGER NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
    PRIMARY KEY (concept_id, prereq_id)
);

CREATE TABLE IF NOT EXISTS cards (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    concept_id INTEGER NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
    front TEXT NOT NULL,
    back TEXT NOT NULL,
    stability REAL NOT NULL DEFAULT 0.0,
    difficulty REAL NOT NULL DEFAULT 0.0,
    reps INTEGER NOT NULL DEFAULT 0,
    lapses INTEGER NOT NULL DEFAULT 0,
    state TEXT NOT NULL DEFAULT 'new',
    last_review TEXT,
    due_at TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    concept_id INTEGER NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
    track TEXT NOT NULL CHECK(track IN ('self_explain', 'guided', 'transfer', 'quiz', 'retest')),
    prompt TEXT NOT NULL,
    user_answer_verbatim TEXT NOT NULL,
    passed INTEGER NOT NULL CHECK(passed IN (0, 1)),
    confidence TEXT NOT NULL CHECK(confidence IN ('guess', 'unsure', 'sure')),
    failure_note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS quiz_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    concept_id INTEGER NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
    question TEXT NOT NULL,
    options_json TEXT NOT NULL,
    correct_index INTEGER NOT NULL,
    refutations_json TEXT NOT NULL,
    explanation TEXT NOT NULL,
    exam_mode TEXT NOT NULL DEFAULT 'standard' CHECK(exam_mode IN ('standard', 'exam_enem')),
    interleaved_tag TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS lessons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    concept_id INTEGER NOT NULL UNIQUE REFERENCES concepts(id) ON DELETE CASCADE,
    mental_map TEXT NOT NULL,
    worked_example_title TEXT NOT NULL,
    worked_example_code TEXT NOT NULL DEFAULT '',
    worked_example_walkthrough TEXT NOT NULL DEFAULT '',
    self_explain_prompt TEXT NOT NULL,
    practice_prompt TEXT NOT NULL DEFAULT '',
    contrastive_note TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS chat_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    concept_id INTEGER NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK(role IN ('user', 'tutor', 'system')),
    content TEXT NOT NULL,
    confidence TEXT NOT NULL DEFAULT '' CHECK(confidence IN ('', 'guess', 'unsure', 'sure')),
    created_at TEXT NOT NULL
);

-- Explicit secondary indexes for hot FSRS, Track B, chat, and DAG queries
CREATE INDEX IF NOT EXISTS idx_cards_due_at ON cards(due_at);
CREATE INDEX IF NOT EXISTS idx_cards_concept_due ON cards(concept_id, due_at);
CREATE INDEX IF NOT EXISTS idx_attempts_concept_track ON attempts(concept_id, track, id);
CREATE INDEX IF NOT EXISTS idx_chat_messages_concept_id ON chat_messages(concept_id, id);
CREATE INDEX IF NOT EXISTS idx_concept_prereqs_prereq_id ON concept_prereqs(prereq_id, concept_id);
CREATE INDEX IF NOT EXISTS idx_facts_topic_id ON facts(topic_id);
CREATE INDEX IF NOT EXISTS idx_quiz_items_concept_id ON quiz_items(concept_id);
CREATE INDEX IF NOT EXISTS idx_concepts_retest
    ON concepts(retest_due_at)
    WHERE retest_due_at IS NOT NULL OR needs_review = 1;

-- Native FTS5 full-text index across facts, lessons, chat_messages, and attempts
CREATE VIRTUAL TABLE IF NOT EXISTS my_ai_teacher_fts USING fts5(
    entity_type UNINDEXED,
    entity_id UNINDEXED,
    topic_id UNINDEXED,
    concept_id UNINDEXED,
    title,
    body,
    tokenize = 'unicode61 remove_diacritics 2'
);

CREATE TRIGGER IF NOT EXISTS trg_facts_fts_ai AFTER INSERT ON facts BEGIN
    INSERT INTO my_ai_teacher_fts (entity_type, entity_id, topic_id, concept_id, title, body)
    VALUES ('fact', NEW.id, NEW.topic_id, NULL, NEW.source, trim(NEW.claim || ' ' || NEW.url_or_ref));
END;

CREATE TRIGGER IF NOT EXISTS trg_facts_fts_ad AFTER DELETE ON facts BEGIN
    DELETE FROM my_ai_teacher_fts WHERE entity_type = 'fact' AND entity_id = OLD.id;
END;

CREATE TRIGGER IF NOT EXISTS trg_facts_fts_au AFTER UPDATE ON facts BEGIN
    DELETE FROM my_ai_teacher_fts WHERE entity_type = 'fact' AND entity_id = OLD.id;
    INSERT INTO my_ai_teacher_fts (entity_type, entity_id, topic_id, concept_id, title, body)
    VALUES ('fact', NEW.id, NEW.topic_id, NULL, NEW.source, trim(NEW.claim || ' ' || NEW.url_or_ref));
END;

CREATE TRIGGER IF NOT EXISTS trg_lessons_fts_ai AFTER INSERT ON lessons BEGIN
    INSERT INTO my_ai_teacher_fts (entity_type, entity_id, topic_id, concept_id, title, body)
    SELECT 'lesson', NEW.id, c.topic_id, NEW.concept_id, NEW.worked_example_title,
           trim(
               NEW.mental_map || ' ' || NEW.worked_example_code || ' ' ||
               NEW.worked_example_walkthrough || ' ' || NEW.self_explain_prompt || ' ' ||
               NEW.practice_prompt || ' ' || NEW.contrastive_note
           )
    FROM concepts c WHERE c.id = NEW.concept_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_lessons_fts_ad AFTER DELETE ON lessons BEGIN
    DELETE FROM my_ai_teacher_fts WHERE entity_type = 'lesson' AND entity_id = OLD.id;
END;

CREATE TRIGGER IF NOT EXISTS trg_lessons_fts_au AFTER UPDATE ON lessons BEGIN
    DELETE FROM my_ai_teacher_fts WHERE entity_type = 'lesson' AND entity_id = OLD.id;
    INSERT INTO my_ai_teacher_fts (entity_type, entity_id, topic_id, concept_id, title, body)
    SELECT 'lesson', NEW.id, c.topic_id, NEW.concept_id, NEW.worked_example_title,
           trim(
               NEW.mental_map || ' ' || NEW.worked_example_code || ' ' ||
               NEW.worked_example_walkthrough || ' ' || NEW.self_explain_prompt || ' ' ||
               NEW.practice_prompt || ' ' || NEW.contrastive_note
           )
    FROM concepts c WHERE c.id = NEW.concept_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_chat_fts_ai AFTER INSERT ON chat_messages BEGIN
    INSERT INTO my_ai_teacher_fts (entity_type, entity_id, topic_id, concept_id, title, body)
    SELECT 'chat', NEW.id, c.topic_id, NEW.concept_id, NEW.role, NEW.content
    FROM concepts c WHERE c.id = NEW.concept_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_chat_fts_ad AFTER DELETE ON chat_messages BEGIN
    DELETE FROM my_ai_teacher_fts WHERE entity_type = 'chat' AND entity_id = OLD.id;
END;

CREATE TRIGGER IF NOT EXISTS trg_chat_fts_au AFTER UPDATE ON chat_messages BEGIN
    DELETE FROM my_ai_teacher_fts WHERE entity_type = 'chat' AND entity_id = OLD.id;
    INSERT INTO my_ai_teacher_fts (entity_type, entity_id, topic_id, concept_id, title, body)
    SELECT 'chat', NEW.id, c.topic_id, NEW.concept_id, NEW.role, NEW.content
    FROM concepts c WHERE c.id = NEW.concept_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_attempts_fts_ai AFTER INSERT ON attempts BEGIN
    INSERT INTO my_ai_teacher_fts (entity_type, entity_id, topic_id, concept_id, title, body)
    SELECT 'attempt', NEW.id, c.topic_id, NEW.concept_id, NEW.track,
           trim(NEW.prompt || ' ' || NEW.user_answer_verbatim || ' ' || NEW.failure_note)
    FROM concepts c WHERE c.id = NEW.concept_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_attempts_fts_ad AFTER DELETE ON attempts BEGIN
    DELETE FROM my_ai_teacher_fts WHERE entity_type = 'attempt' AND entity_id = OLD.id;
END;

CREATE TRIGGER IF NOT EXISTS trg_attempts_fts_au AFTER UPDATE ON attempts BEGIN
    DELETE FROM my_ai_teacher_fts WHERE entity_type = 'attempt' AND entity_id = OLD.id;
    INSERT INTO my_ai_teacher_fts (entity_type, entity_id, topic_id, concept_id, title, body)
    SELECT 'attempt', NEW.id, c.topic_id, NEW.concept_id, NEW.track,
           trim(NEW.prompt || ' ' || NEW.user_answer_verbatim || ' ' || NEW.failure_note)
    FROM concepts c WHERE c.id = NEW.concept_id;
END;

-- ON DELETE CASCADE in SQLite does not fire child triggers; clean up FTS rows explicitly
CREATE TRIGGER IF NOT EXISTS trg_topics_fts_ad AFTER DELETE ON topics BEGIN
    DELETE FROM my_ai_teacher_fts WHERE topic_id = OLD.id;
END;

CREATE TRIGGER IF NOT EXISTS trg_concepts_fts_ad AFTER DELETE ON concepts BEGIN
    DELETE FROM my_ai_teacher_fts WHERE concept_id = OLD.id;
END;
"""


class TutorDB:
    def __init__(self, path: Path | str | None = None) -> None:
        self.path = Path(path) if path is not None else default_db_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.path), timeout=5.0, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA synchronous=NORMAL")
        self.conn.execute("PRAGMA busy_timeout=5000")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.executescript(SCHEMA_SQL)
        self._run_migrations()
        self.conn.commit()

    def _run_migrations(self) -> None:
        cols = {
            row["name"]
            for row in self.conn.execute("PRAGMA table_info(concepts)").fetchall()
        }
        if "tutor_conversation_id" not in cols:
            self.conn.execute(
                "ALTER TABLE concepts ADD COLUMN tutor_conversation_id TEXT NOT NULL DEFAULT ''"
            )
        if "counterintuitive" not in cols:
            self.conn.execute(
                "ALTER TABLE concepts ADD COLUMN counterintuitive INTEGER NOT NULL DEFAULT 0"
            )
        if "ps_i_turns" not in cols:
            self.conn.execute(
                "ALTER TABLE concepts ADD COLUMN ps_i_turns INTEGER NOT NULL DEFAULT 0"
            )
        user_version = int(self.conn.execute("PRAGMA user_version").fetchone()[0])
        if user_version < FTS_SCHEMA_VERSION:
            self.rebuild_fts()
            self.conn.execute(f"PRAGMA user_version = {FTS_SCHEMA_VERSION}")

    def rebuild_fts(self) -> None:
        """Idempotently rebuild the FTS5 index from canonical tables."""
        self.conn.execute("DELETE FROM my_ai_teacher_fts")
        self.conn.execute(
            """
            INSERT INTO my_ai_teacher_fts (entity_type, entity_id, topic_id, concept_id, title, body)
            SELECT 'fact', f.id, f.topic_id, NULL, f.source, trim(f.claim || ' ' || f.url_or_ref)
            FROM facts f
            """
        )
        self.conn.execute(
            """
            INSERT INTO my_ai_teacher_fts (entity_type, entity_id, topic_id, concept_id, title, body)
            SELECT 'lesson', l.id, c.topic_id, l.concept_id, l.worked_example_title,
                   trim(
                       l.mental_map || ' ' || l.worked_example_code || ' ' ||
                       l.worked_example_walkthrough || ' ' || l.self_explain_prompt || ' ' ||
                       l.practice_prompt || ' ' || l.contrastive_note
                   )
            FROM lessons l
            JOIN concepts c ON c.id = l.concept_id
            """
        )
        self.conn.execute(
            """
            INSERT INTO my_ai_teacher_fts (entity_type, entity_id, topic_id, concept_id, title, body)
            SELECT 'chat', m.id, c.topic_id, m.concept_id, m.role, m.content
            FROM chat_messages m
            JOIN concepts c ON c.id = m.concept_id
            """
        )
        self.conn.execute(
            """
            INSERT INTO my_ai_teacher_fts (entity_type, entity_id, topic_id, concept_id, title, body)
            SELECT 'attempt', a.id, c.topic_id, a.concept_id, a.track,
                   trim(a.prompt || ' ' || a.user_answer_verbatim || ' ' || a.failure_note)
            FROM attempts a
            JOIN concepts c ON c.id = a.concept_id
            """
        )
        self.conn.commit()

    def require_valid_dag(self, topic_slug: str) -> None:
        report = validate_dag(self, topic_slug)
        if not report.ok:
            raise ValidationError("; ".join(report.errors))

    def close(self) -> None:
        self.conn.close()

    def _topic_row(self, topic_slug: str) -> sqlite3.Row:
        row = self.conn.execute(
            "SELECT * FROM topics WHERE slug = ?", (topic_slug,)
        ).fetchone()
        if row is None:
            raise KeyError(f"Topic '{topic_slug}' not found.")
        return row

    def _concept_row(self, topic_slug: str, concept_slug: str) -> sqlite3.Row:
        row = self.conn.execute(
            """
            SELECT c.*, t.slug AS topic_slug, t.mode AS topic_mode
            FROM concepts c
            JOIN topics t ON t.id = c.topic_id
            WHERE t.slug = ? AND c.slug = ?
            """,
            (topic_slug, concept_slug),
        ).fetchone()
        if row is None:
            raise KeyError(f"Concept '{topic_slug}/{concept_slug}' not found.")
        return row

    # ---- Topics & Grounded Facts ----

    def init_topic(
        self, slug: str, title: str, mode: str = "technical", now: datetime | None = None
    ) -> dict[str, Any]:
        if mode not in VALID_TOPIC_MODES:
            raise ValidationError(f"Invalid topic mode '{mode}'.")
        ts = _iso(_utc_now(now))
        self.conn.execute(
            "INSERT INTO topics (slug, title, mode, created_at) VALUES (?, ?, ?, ?)",
            (slug.strip(), title.strip(), mode, ts),
        )
        self.conn.commit()
        return dict(self._topic_row(slug.strip()))

    def list_topics(self) -> list[dict[str, Any]]:
        rows = self.conn.execute("SELECT * FROM topics ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]

    def add_fact(
        self,
        topic_slug: str,
        source: str,
        claim: str,
        url_or_ref: str = "",
        now: datetime | None = None,
    ) -> int:
        if not source.strip() or not claim.strip():
            raise ValidationError("Fact requires non-empty source and claim.")
        topic = self._topic_row(topic_slug)
        cur = self.conn.execute(
            """
            INSERT INTO facts (topic_id, source, claim, url_or_ref, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (topic["id"], source.strip(), claim.strip(), url_or_ref.strip(), _iso(_utc_now(now))),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def list_facts(self, topic_slug: str) -> list[dict[str, Any]]:
        topic = self._topic_row(topic_slug)
        rows = self.conn.execute(
            "SELECT * FROM facts WHERE topic_id = ? ORDER BY id ASC", (topic["id"],)
        ).fetchall()
        return [dict(r) for r in rows]

    # ---- Concepts & DAG ----

    def add_concept(
        self,
        topic_slug: str,
        slug: str,
        title: str,
        prereqs: list[str] | None = None,
        confusable_group: str = "",
        counterintuitive: bool = False,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        topic = self._topic_row(topic_slug)
        ts = _iso(_utc_now(now))
        self.conn.execute(
            """
            INSERT INTO concepts (topic_id, slug, title, confusable_group, counterintuitive, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                topic["id"],
                slug.strip(),
                title.strip(),
                confusable_group.strip(),
                1 if counterintuitive else 0,
                ts,
            ),
        )
        self.conn.commit()
        for prereq_slug in prereqs or []:
            self.add_prereq(topic_slug, slug.strip(), prereq_slug.strip())
        return self.get_concept(topic_slug, slug.strip())

    def add_prereq(self, topic_slug: str, concept_slug: str, prereq_slug: str) -> None:
        if concept_slug.strip() == prereq_slug.strip():
            raise ValidationError(
                f"Concept '{concept_slug.strip()}' cannot depend on itself."
            )
        c = self._concept_row(topic_slug, concept_slug)
        p = self._concept_row(topic_slug, prereq_slug)
        self.conn.execute(
            "INSERT OR IGNORE INTO concept_prereqs (concept_id, prereq_id) VALUES (?, ?)",
            (c["id"], p["id"]),
        )
        self.conn.commit()

    def get_concept(self, topic_slug: str, concept_slug: str) -> dict[str, Any]:
        row = self._concept_row(topic_slug, concept_slug)
        prereq_rows = self.conn.execute(
            """
            SELECT p.slug, p.stage
            FROM concept_prereqs cp
            JOIN concepts p ON p.id = cp.prereq_id
            WHERE cp.concept_id = ?
            ORDER BY p.slug ASC
            """,
            (row["id"],),
        ).fetchall()
        data = dict(row)
        data["prereqs"] = [r["slug"] for r in prereq_rows]
        data["auto_explain_faded"] = data["auto_explain_streak"] >= 2
        data["counterintuitive"] = bool(data.get("counterintuitive", 0))
        data["ps_i_turns"] = int(data.get("ps_i_turns", 0))
        prereqs_ready = all(
            r["stage"] in ("transfer_1", "mastered") for r in prereq_rows
        )
        data["ps_i_eligible"] = bool(
            data["counterintuitive"]
            and prereqs_ready
            and data["stage"] in ("unseen", "mapped")
            and data["ps_i_turns"] < 2
        )
        return data

    def increment_ps_i_turns(
        self, topic_slug: str, concept_slug: str, now: datetime | None = None
    ) -> int:
        c = self._concept_row(topic_slug, concept_slug)
        next_turns = int(c["ps_i_turns"]) + 1
        self.conn.execute(
            "UPDATE concepts SET ps_i_turns = ?, updated_at = ? WHERE id = ?",
            (next_turns, _iso(_utc_now(now)), c["id"]),
        )
        self.conn.commit()
        return next_turns

    def list_concepts(self, topic_slug: str) -> list[dict[str, Any]]:
        topic = self._topic_row(topic_slug)
        rows = self.conn.execute(
            "SELECT slug FROM concepts WHERE topic_id = ? ORDER BY id ASC", (topic["id"],)
        ).fetchall()
        return [self.get_concept(topic_slug, r["slug"]) for r in rows]

    def promote_concept(
        self,
        topic_slug: str,
        concept_slug: str,
        target_stage: str,
        force: bool = False,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        if target_stage not in VALID_STAGES:
            raise ValidationError(f"Invalid stage '{target_stage}'.")
        if not force:
            report = validate_concept_promotion(self, topic_slug, concept_slug, target_stage)
            if not report.ok:
                raise ValidationError("; ".join(report.errors))
        c = self._concept_row(topic_slug, concept_slug)
        self.conn.execute(
            "UPDATE concepts SET stage = ?, updated_at = ? WHERE id = ?",
            (target_stage, _iso(_utc_now(now)), c["id"]),
        )
        self.conn.commit()
        return self.get_concept(topic_slug, concept_slug)

    # ---- Track A: Stationary Atomic FSRS Cards ----

    def add_card(
        self,
        topic_slug: str,
        concept_slug: str,
        front: str,
        back: str,
        now: datetime | None = None,
    ) -> int:
        if not front.strip() or not back.strip():
            raise ValidationError("Card front and back must be non-empty.")
        self.require_valid_dag(topic_slug)
        c = self._concept_row(topic_slug, concept_slug)
        ts = _iso(_utc_now(now))
        cur = self.conn.execute(
            """
            INSERT INTO cards (concept_id, front, back, due_at, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (c["id"], front.strip(), back.strip(), ts, ts),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def get_card(self, card_id: int) -> dict[str, Any]:
        row = self.conn.execute(
            """
            SELECT k.*, c.slug AS concept_slug, c.title AS concept_title, t.slug AS topic_slug
            FROM cards k
            JOIN concepts c ON c.id = k.concept_id
            JOIN topics t ON t.id = c.topic_id
            WHERE k.id = ?
            """,
            (card_id,),
        ).fetchone()
        if row is None:
            raise KeyError(f"Card {card_id} not found.")
        return dict(row)

    def due_cards(
        self, topic_slug: str | None = None, now: datetime | None = None, limit: int = 20
    ) -> list[dict[str, Any]]:
        ts = _iso(_utc_now(now))
        if topic_slug:
            rows = self.conn.execute(
                """
                SELECT k.*, c.slug AS concept_slug, c.title AS concept_title, t.slug AS topic_slug
                FROM cards k
                JOIN concepts c ON c.id = k.concept_id
                JOIN topics t ON t.id = c.topic_id
                WHERE t.slug = ? AND k.due_at <= ?
                ORDER BY k.due_at ASC
                LIMIT ?
                """,
                (topic_slug, ts, limit),
            ).fetchall()
        else:
            rows = self.conn.execute(
                """
                SELECT k.*, c.slug AS concept_slug, c.title AS concept_title, t.slug AS topic_slug
                FROM cards k
                JOIN concepts c ON c.id = k.concept_id
                JOIN topics t ON t.id = c.topic_id
                WHERE k.due_at <= ?
                ORDER BY k.due_at ASC
                LIMIT ?
                """,
                (ts, limit),
            ).fetchall()
        return [dict(r) for r in rows]

    def review_card(
        self, card_id: int, rating: Rating | int, now: datetime | None = None
    ) -> dict[str, Any]:
        card = self.get_card(card_id)
        ts = _utc_now(now)
        current = CardState(
            stability=float(card["stability"]),
            difficulty=float(card["difficulty"]),
            reps=int(card["reps"]),
            lapses=int(card["lapses"]),
            state=str(card["state"]),
            last_review=_parse_iso(card["last_review"]),
            due_at=_parse_iso(card["due_at"]),
        )
        updated = fsrs_review(current, rating, now=ts)
        self.conn.execute(
            """
            UPDATE cards
            SET stability = ?, difficulty = ?, reps = ?, lapses = ?,
                state = ?, last_review = ?, due_at = ?
            WHERE id = ?
            """,
            (
                updated.stability,
                updated.difficulty,
                updated.reps,
                updated.lapses,
                updated.state,
                _iso(updated.last_review),
                _iso(updated.due_at),
                card_id,
            ),
        )
        self.conn.commit()
        return self.get_card(card_id)

    # ---- Track B: Constructive Attempts, Transfers & Refutational Quizzes ----

    def log_attempt(
        self,
        topic_slug: str,
        concept_slug: str,
        track: str,
        prompt: str,
        user_answer: str,
        passed: bool,
        confidence: str,
        failure_note: str = "",
        now: datetime | None = None,
    ) -> int:
        if track not in VALID_TRACKS:
            raise ValidationError(f"Invalid track '{track}'.")
        if confidence not in VALID_CONFIDENCES:
            raise ValidationError(f"Invalid confidence '{confidence}'.")

        c = self._concept_row(topic_slug, concept_slug)
        ts = _utc_now(now)
        cur = self.conn.execute(
            """
            INSERT INTO attempts (
                concept_id, track, prompt, user_answer_verbatim,
                passed, confidence, failure_note, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                c["id"],
                track,
                prompt.strip(),
                user_answer.strip(),
                1 if passed else 0,
                confidence,
                failure_note.strip(),
                _iso(ts),
            ),
        )

        # Update concept signals WITHOUT touching Track A FSRS cards!
        needs_review = int(c["needs_review"])
        retest_due_at = c["retest_due_at"]
        streak = int(c["auto_explain_streak"])

        if track == "self_explain":
            streak = (streak + 1) if (passed and confidence != "guess") else 0

        if not passed:
            needs_review = 1
            if confidence == "sure":
                # Butler et al. (2011): high-confidence errors relapse without short retest
                retest_due_at = _iso(ts + timedelta(hours=24))
        elif confidence != "guess" and track in ("retest", "transfer", "quiz"):
            due_dt = _parse_iso(retest_due_at)
            if due_dt is not None:
                # Never clear a 24h hypercorrection retest before the delay elapses
                if ts >= due_dt:
                    needs_review = 0
                    retest_due_at = None
            else:
                needs_review = 0

        self.conn.execute(
            """
            UPDATE concepts
            SET needs_review = ?, retest_due_at = ?, auto_explain_streak = ?, updated_at = ?
            WHERE id = ?
            """,
            (needs_review, retest_due_at, streak, _iso(ts), c["id"]),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def list_attempts(
        self, topic_slug: str, concept_slug: str | None = None, limit: int | None = 50
    ) -> list[dict[str, Any]]:
        if concept_slug:
            c = self._concept_row(topic_slug, concept_slug)
            if limit is None:
                rows = self.conn.execute(
                    "SELECT * FROM attempts WHERE concept_id = ? ORDER BY id ASC",
                    (c["id"],),
                ).fetchall()
            else:
                rows = self.conn.execute(
                    "SELECT * FROM attempts WHERE concept_id = ? ORDER BY id ASC LIMIT ?",
                    (c["id"], limit),
                ).fetchall()
        else:
            topic = self._topic_row(topic_slug)
            if limit is None:
                rows = self.conn.execute(
                    """
                    SELECT a.*, c.slug AS concept_slug
                    FROM attempts a
                    JOIN concepts c ON c.id = a.concept_id
                    WHERE c.topic_id = ?
                    ORDER BY a.id DESC
                    """,
                    (topic["id"],),
                ).fetchall()
            else:
                rows = self.conn.execute(
                    """
                    SELECT a.*, c.slug AS concept_slug
                    FROM attempts a
                    JOIN concepts c ON c.id = a.concept_id
                    WHERE c.topic_id = ?
                    ORDER BY a.id DESC
                    LIMIT ?
                    """,
                    (topic["id"], limit),
                ).fetchall()
        return [dict(r) for r in rows]

    def add_quiz_item(
        self,
        topic_slug: str,
        concept_slug: str,
        question: str,
        options: list[str],
        correct_index: int,
        refutations: dict[str, str],
        explanation: str,
        exam_mode: str | None = None,
        interleaved_tag: str = "",
        now: datetime | None = None,
    ) -> int:
        self.require_valid_dag(topic_slug)
        c = self._concept_row(topic_slug, concept_slug)
        mode = exam_mode or ("exam_enem" if c["topic_mode"] == "exam_enem" else "standard")
        validate_quiz_item(options, correct_index, refutations, exam_mode=mode)
        if not question.strip() or not explanation.strip():
            raise ValidationError("Quiz question and explanation must be non-empty.")

        norm_ref = {str(k): str(v).strip() for k, v in refutations.items()}
        cur = self.conn.execute(
            """
            INSERT INTO quiz_items (
                concept_id, question, options_json, correct_index,
                refutations_json, explanation, exam_mode, interleaved_tag, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                c["id"],
                question.strip(),
                json.dumps(options, ensure_ascii=False),
                correct_index,
                json.dumps(norm_ref, ensure_ascii=False),
                explanation.strip(),
                mode,
                interleaved_tag.strip(),
                _iso(_utc_now(now)),
            ),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def list_quiz_items(
        self,
        topic_slug: str | None = None,
        concept_slug: str | None = None,
        interleaved_only: bool = False,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT q.*, c.slug AS concept_slug, c.title AS concept_title,
                   c.stage AS concept_stage, c.confusable_group, t.slug AS topic_slug
            FROM quiz_items q
            JOIN concepts c ON c.id = q.concept_id
            JOIN topics t ON t.id = c.topic_id
            WHERE 1=1
        """
        params: list[Any] = []
        if topic_slug:
            query += " AND t.slug = ?"
            params.append(topic_slug)
        if concept_slug:
            query += " AND c.slug = ?"
            params.append(concept_slug)
        if interleaved_only:
            # Respect Brunmair & Richter (2019) + Carvalho & Goldstone (2014):
            # only interleave concepts already past unseen and tagged as confusable.
            query += " AND c.stage != 'unseen' AND (c.confusable_group != '' OR q.interleaved_tag != '')"
        query += " ORDER BY q.id ASC"
        rows = self.conn.execute(query, params).fetchall()
        items: list[dict[str, Any]] = []
        for r in rows:
            item = dict(r)
            item["options"] = json.loads(item.pop("options_json"))
            item["refutations"] = json.loads(item.pop("refutations_json"))
            items.append(item)

        if interleaved_only and len(items) > 1:
            # Actively interleave items round-robin across concepts within each
            # confusable cluster so consecutive items discriminate between concepts.
            clusters: dict[str, dict[int, list[dict[str, Any]]]] = {}
            for it in items:
                cluster_key = str(it.get("confusable_group") or it.get("interleaved_tag") or "")
                cid = int(it["concept_id"])
                clusters.setdefault(cluster_key, {}).setdefault(cid, []).append(it)
            mixed: list[dict[str, Any]] = []
            for concept_buckets in clusters.values():
                queues = list(concept_buckets.values())
                while any(queues):
                    for q in queues:
                        if q:
                            mixed.append(q.pop(0))
            return mixed
        return items

    def answer_quiz_item(
        self,
        quiz_item_id: int,
        selected_index: int,
        confidence: str,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        row = self.conn.execute(
            """
            SELECT q.*, c.slug AS concept_slug, c.retest_due_at AS concept_retest_due_at,
                   t.slug AS topic_slug
            FROM quiz_items q
            JOIN concepts c ON c.id = q.concept_id
            JOIN topics t ON t.id = c.topic_id
            WHERE q.id = ?
            """,
            (quiz_item_id,),
        ).fetchone()
        if row is None:
            raise KeyError(f"Quiz item {quiz_item_id} not found.")

        options: list[str] = json.loads(row["options_json"])
        refutations: dict[str, str] = json.loads(row["refutations_json"])
        if not (0 <= selected_index < len(options)):
            raise ValidationError("selected_index out of range.")

        ts = _utc_now(now)
        correct_index = int(row["correct_index"])
        passed = selected_index == correct_index
        chosen_text = options[selected_index]
        refutation = "" if passed else refutations.get(str(selected_index), "")

        prior_retest_dt = _parse_iso(row["concept_retest_due_at"])
        track = "retest" if (prior_retest_dt is not None and ts >= prior_retest_dt) else "quiz"

        failure_note = (
            f"Selected distractor [{selected_index}]: {refutation}" if not passed else ""
        )
        attempt_id = self.log_attempt(
            topic_slug=row["topic_slug"],
            concept_slug=row["concept_slug"],
            track=track,
            prompt=row["question"],
            user_answer=chosen_text,
            passed=passed,
            confidence=confidence,
            failure_note=failure_note,
            now=ts,
        )
        updated_concept = self.get_concept(row["topic_slug"], row["concept_slug"])
        if updated_concept["stage"] == "unseen":
            next_stage = "guided" if (passed and confidence != "guess") else "mapped"
            updated_concept = self.promote_concept(
                row["topic_slug"], row["concept_slug"], next_stage, now=ts
            )
        elif updated_concept["stage"] == "mapped" and passed and confidence != "guess":
            updated_concept = self.promote_concept(
                row["topic_slug"], row["concept_slug"], "guided", now=ts
            )
        retest_cleared = bool(
            prior_retest_dt is not None and updated_concept["retest_due_at"] is None
        )

        return {
            "attempt_id": attempt_id,
            "quiz_item_id": quiz_item_id,
            "passed": passed,
            "selected_index": selected_index,
            "correct_index": correct_index,
            "correct_option": options[correct_index],
            "refutation": refutation,
            "explanation": row["explanation"],
            "confidence": confidence,
            "false_positive_risk": bool(passed and confidence == "guess"),
            "hypercorrection_retest_scheduled": bool((not passed) and confidence == "sure"),
            "retest_cleared": retest_cleared,
            "retest_still_pending_until": updated_concept["retest_due_at"],
        }

    # ---- Structured Lessons & Concept-Scoped Tutor Chat ----

    def save_lesson(
        self,
        topic_slug: str,
        concept_slug: str,
        mental_map: str,
        worked_example_title: str,
        worked_example_code: str,
        worked_example_walkthrough: str,
        self_explain_prompt: str,
        practice_prompt: str = "",
        contrastive_note: str = "",
        now: datetime | None = None,
    ) -> dict[str, Any]:
        if not mental_map.strip() or not worked_example_title.strip() or not self_explain_prompt.strip():
            raise ValidationError(
                "Lesson requires non-empty mental_map, worked_example_title, and self_explain_prompt."
            )
        self.require_valid_dag(topic_slug)
        c = self._concept_row(topic_slug, concept_slug)
        ts = _iso(_utc_now(now))
        self.conn.execute(
            """
            INSERT INTO lessons (
                concept_id, mental_map, worked_example_title, worked_example_code,
                worked_example_walkthrough, self_explain_prompt, practice_prompt,
                contrastive_note, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(concept_id) DO UPDATE SET
                mental_map = excluded.mental_map,
                worked_example_title = excluded.worked_example_title,
                worked_example_code = excluded.worked_example_code,
                worked_example_walkthrough = excluded.worked_example_walkthrough,
                self_explain_prompt = excluded.self_explain_prompt,
                practice_prompt = excluded.practice_prompt,
                contrastive_note = excluded.contrastive_note,
                updated_at = excluded.updated_at
            """,
            (
                c["id"],
                mental_map.strip(),
                worked_example_title.strip(),
                worked_example_code.strip(),
                worked_example_walkthrough.strip(),
                self_explain_prompt.strip(),
                practice_prompt.strip(),
                contrastive_note.strip(),
                ts,
            ),
        )
        self.conn.commit()
        lesson = self.get_lesson(topic_slug, concept_slug)
        assert lesson is not None
        return lesson

    def get_lesson(self, topic_slug: str, concept_slug: str) -> dict[str, Any] | None:
        c = self._concept_row(topic_slug, concept_slug)
        row = self.conn.execute(
            "SELECT * FROM lessons WHERE concept_id = ?", (c["id"],)
        ).fetchone()
        if row is None:
            return None
        data = dict(row)
        data["topic_slug"] = topic_slug
        data["concept_slug"] = concept_slug
        return data

    def add_chat_message(
        self,
        topic_slug: str,
        concept_slug: str,
        role: str,
        content: str,
        confidence: str = "",
        now: datetime | None = None,
    ) -> dict[str, Any]:
        if role not in VALID_CHAT_ROLES:
            raise ValidationError(f"Invalid chat role '{role}'.")
        if confidence and confidence not in VALID_CONFIDENCES:
            raise ValidationError(f"Invalid confidence '{confidence}'.")
        if not content.strip():
            raise ValidationError("Chat message content must be non-empty.")
        c = self._concept_row(topic_slug, concept_slug)
        ts = _iso(_utc_now(now))
        cur = self.conn.execute(
            """
            INSERT INTO chat_messages (concept_id, role, content, confidence, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (c["id"], role, content.strip(), confidence, ts),
        )
        self.conn.commit()
        row = self.conn.execute(
            "SELECT * FROM chat_messages WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
        return dict(row)

    def list_chat_messages(
        self, topic_slug: str, concept_slug: str, limit: int = 100
    ) -> list[dict[str, Any]]:
        c = self._concept_row(topic_slug, concept_slug)
        rows = self.conn.execute(
            "SELECT * FROM chat_messages WHERE concept_id = ? ORDER BY id ASC LIMIT ?",
            (c["id"], limit),
        ).fetchall()
        return [dict(r) for r in rows]

    def set_concept_conversation_id(
        self,
        topic_slug: str,
        concept_slug: str,
        conversation_id: str,
        now: datetime | None = None,
    ) -> None:
        c = self._concept_row(topic_slug, concept_slug)
        self.conn.execute(
            "UPDATE concepts SET tutor_conversation_id = ?, updated_at = ? WHERE id = ?",
            (conversation_id.strip(), _iso(_utc_now(now)), c["id"]),
        )
        self.conn.commit()

    # ---- Recursive CTE DAG Queries ----

    def prerequisite_chain(self, topic_slug: str, concept_slug: str) -> list[dict[str, Any]]:
        """Return transitive upstream prerequisites with minimum hop depth (cycle-safe)."""
        c = self._concept_row(topic_slug, concept_slug)
        rows = self.conn.execute(
            """
            WITH RECURSIVE chain(concept_id, depth, path) AS (
                SELECT cp.prereq_id, 1, ',' || cp.concept_id || ',' || cp.prereq_id || ','
                FROM concept_prereqs cp
                WHERE cp.concept_id = ?
                UNION ALL
                SELECT cp.prereq_id, ch.depth + 1, ch.path || cp.prereq_id || ','
                FROM concept_prereqs cp
                JOIN chain ch ON cp.concept_id = ch.concept_id
                WHERE instr(ch.path, ',' || cp.prereq_id || ',') = 0
            )
            SELECT c.id, c.slug, c.title, c.stage, c.needs_review, MIN(ch.depth) AS depth
            FROM chain ch
            JOIN concepts c ON c.id = ch.concept_id
            WHERE c.id != ?
            GROUP BY c.id, c.slug, c.title, c.stage, c.needs_review
            ORDER BY depth ASC, c.slug ASC
            """,
            (c["id"], c["id"]),
        ).fetchall()
        return [
            {
                "id": int(r["id"]),
                "slug": r["slug"],
                "title": r["title"],
                "stage": r["stage"],
                "needs_review": bool(r["needs_review"]),
                "depth": int(r["depth"]),
                "blocking": r["stage"] not in ("transfer_1", "mastered"),
            }
            for r in rows
        ]

    def blocked_dependents(self, topic_slug: str, concept_slug: str) -> list[dict[str, Any]]:
        """Return transitive downstream concepts depending on this concept (cycle-safe)."""
        c = self._concept_row(topic_slug, concept_slug)
        rows = self.conn.execute(
            """
            WITH RECURSIVE deps(concept_id, depth, path) AS (
                SELECT cp.concept_id, 1, ',' || cp.prereq_id || ',' || cp.concept_id || ','
                FROM concept_prereqs cp
                WHERE cp.prereq_id = ?
                UNION ALL
                SELECT cp.concept_id, d.depth + 1, d.path || cp.concept_id || ','
                FROM concept_prereqs cp
                JOIN deps d ON cp.prereq_id = d.concept_id
                WHERE instr(d.path, ',' || cp.concept_id || ',') = 0
            )
            SELECT c.id, c.slug, c.title, c.stage, c.needs_review, MIN(d.depth) AS depth
            FROM deps d
            JOIN concepts c ON c.id = d.concept_id
            WHERE c.id != ?
            GROUP BY c.id, c.slug, c.title, c.stage, c.needs_review
            ORDER BY depth ASC, c.slug ASC
            """,
            (c["id"], c["id"]),
        ).fetchall()
        return [
            {
                "id": int(r["id"]),
                "slug": r["slug"],
                "title": r["title"],
                "stage": r["stage"],
                "needs_review": bool(r["needs_review"]),
                "depth": int(r["depth"]),
            }
            for r in rows
        ]

    def next_unlocked_concepts(self, topic_slug: str) -> list[dict[str, Any]]:
        """Return unseen/mapped concepts whose transitive prerequisites are all satisfied."""
        topic = self._topic_row(topic_slug)
        rows = self.conn.execute(
            """
            WITH RECURSIVE
            ancestors(origin_id, prereq_id, path) AS (
                SELECT cp.concept_id, cp.prereq_id, ',' || cp.concept_id || ',' || cp.prereq_id || ','
                FROM concept_prereqs cp
                JOIN concepts c ON c.id = cp.concept_id
                WHERE c.topic_id = ?
                UNION ALL
                SELECT a.origin_id, cp.prereq_id, a.path || cp.prereq_id || ','
                FROM ancestors a
                JOIN concept_prereqs cp ON cp.concept_id = a.prereq_id
                WHERE instr(a.path, ',' || cp.prereq_id || ',') = 0
            ),
            descendants(origin_id, dep_id, path) AS (
                SELECT cp.prereq_id, cp.concept_id, ',' || cp.prereq_id || ',' || cp.concept_id || ','
                FROM concept_prereqs cp
                JOIN concepts c ON c.id = cp.prereq_id
                WHERE c.topic_id = ?
                UNION ALL
                SELECT d.origin_id, cp.concept_id, d.path || cp.concept_id || ','
                FROM descendants d
                JOIN concept_prereqs cp ON cp.prereq_id = d.dep_id
                WHERE instr(d.path, ',' || cp.concept_id || ',') = 0
            )
            SELECT c.slug,
                   COUNT(DISTINCT CASE WHEN d.dep_id != c.id THEN d.dep_id END) AS unlocks_count
            FROM concepts c
            LEFT JOIN descendants d ON d.origin_id = c.id
            WHERE c.topic_id = ?
              AND c.stage IN ('unseen', 'mapped')
              AND NOT EXISTS (
                  SELECT 1
                  FROM ancestors a
                  JOIN concepts p ON p.id = a.prereq_id
                  WHERE a.origin_id = c.id
                    AND p.id != c.id
                    AND p.stage NOT IN ('transfer_1', 'mastered')
              )
            GROUP BY c.id, c.slug
            ORDER BY unlocks_count DESC, c.id ASC
            """,
            (topic["id"], topic["id"], topic["id"]),
        ).fetchall()
        results: list[dict[str, Any]] = []
        for r in rows:
            concept = self.get_concept(topic_slug, r["slug"])
            concept["unlocks_count"] = int(r["unlocks_count"])
            results.append(concept)
        return results

    # ---- Native FTS5 Full-Text Search (Read-Only, Never Touches Track A) ----

    def search(
        self,
        query: str,
        *,
        topic_slug: str | None = None,
        concept_slug: str | None = None,
        types: list[str] | tuple[str, ...] | None = None,
        failed_only: bool = False,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        """Full-text search across facts, lessons, chat_messages, and attempts."""
        fts_query = _build_fts_query(query)
        if not fts_query:
            return []

        entity_types: list[str] | None = None
        if types is not None:
            entity_types = [t.strip() for t in types if t and t.strip()]
            invalid = [t for t in entity_types if t not in VALID_SEARCH_TYPES]
            if invalid:
                raise ValidationError(
                    f"Invalid search type(s): {', '.join(invalid)}. "
                    f"Allowed: {', '.join(VALID_SEARCH_TYPES)}"
                )
            if not entity_types:
                return []

        if failed_only:
            if entity_types is not None and "attempt" not in entity_types:
                return []
            entity_types = ["attempt"]

        limit = max(1, min(int(limit), 200))

        sql = """
            SELECT f.entity_type,
                   f.entity_id,
                   t.slug AS topic_slug,
                   COALESCE(c.slug, '') AS concept_slug,
                   COALESCE(c.title, '') AS concept_title,
                   f.title,
                   snippet(my_ai_teacher_fts, 5, '[', ']', '...', 18) AS snippet,
                   bm25(my_ai_teacher_fts) AS rank,
                   a.passed AS attempt_passed,
                   a.confidence AS attempt_confidence,
                   a.failure_note AS attempt_failure_note
            FROM my_ai_teacher_fts f
            JOIN topics t ON t.id = f.topic_id
            LEFT JOIN concepts c ON c.id = f.concept_id
            LEFT JOIN attempts a ON f.entity_type = 'attempt' AND a.id = f.entity_id
            WHERE my_ai_teacher_fts MATCH ?
        """
        params: list[Any] = [fts_query]

        if topic_slug:
            sql += " AND t.slug = ?"
            params.append(topic_slug)
        if concept_slug:
            sql += " AND c.slug = ?"
            params.append(concept_slug)
        if entity_types:
            placeholders = ", ".join("?" for _ in entity_types)
            sql += f" AND f.entity_type IN ({placeholders})"
            params.extend(entity_types)
        if failed_only:
            sql += " AND a.passed = 0"

        sql += " ORDER BY rank ASC, f.entity_id DESC LIMIT ?"
        params.append(limit)

        rows = self.conn.execute(sql, params).fetchall()
        results: list[dict[str, Any]] = []
        for r in rows:
            item: dict[str, Any] = {
                "entity_type": r["entity_type"],
                "entity_id": int(r["entity_id"]),
                "topic_slug": r["topic_slug"],
                "concept_slug": r["concept_slug"],
                "concept_title": r["concept_title"],
                "title": r["title"],
                "snippet": r["snippet"],
                "rank": float(r["rank"]),
            }
            if r["entity_type"] == "attempt":
                item["passed"] = int(r["attempt_passed"]) if r["attempt_passed"] is not None else 0
                item["confidence"] = r["attempt_confidence"] or ""
                item["failure_note"] = r["attempt_failure_note"] or ""
            results.append(item)
        return results

    def concept_detail(self, topic_slug: str, concept_slug: str) -> dict[str, Any]:
        topic = dict(self._topic_row(topic_slug))
        concept = self.get_concept(topic_slug, concept_slug)
        lesson = self.get_lesson(topic_slug, concept_slug)
        facts = self.list_facts(topic_slug)
        attempts = self.list_attempts(topic_slug, concept_slug)
        chat_messages = self.list_chat_messages(topic_slug, concept_slug)
        prereq_chain = self.prerequisite_chain(topic_slug, concept_slug)
        blocked_dependents = self.blocked_dependents(topic_slug, concept_slug)
        quiz_count = int(
            self.conn.execute(
                "SELECT COUNT(*) FROM quiz_items WHERE concept_id = ?", (concept["id"],)
            ).fetchone()[0]
        )
        cards_count = int(
            self.conn.execute(
                "SELECT COUNT(*) FROM cards WHERE concept_id = ?", (concept["id"],)
            ).fetchone()[0]
        )
        return {
            "topic": topic,
            "concept": concept,
            "lesson": lesson,
            "facts": facts,
            "quiz_count": quiz_count,
            "cards_count": cards_count,
            "attempts": attempts,
            "chat_messages": chat_messages,
            "prereq_chain": prereq_chain,
            "blocked_dependents": blocked_dependents,
        }

    # ---- Overview / Dashboard ----

    def status_summary(self, now: datetime | None = None) -> dict[str, Any]:
        ts_dt = _utc_now(now)
        ts = _iso(ts_dt)
        topics = self.list_topics()
        due_cards_count = int(
            self.conn.execute(
                "SELECT COUNT(*) FROM cards WHERE due_at <= ?", (ts,)
            ).fetchone()[0]
        )
        retest_rows = self.conn.execute(
            """
            SELECT c.slug AS concept_slug, c.title, c.needs_review, c.retest_due_at, t.slug AS topic_slug
            FROM concepts c
            JOIN topics t ON t.id = c.topic_id
            WHERE c.retest_due_at IS NOT NULL OR c.needs_review = 1
            ORDER BY c.retest_due_at ASC
            """
        ).fetchall()
        pending_retests: list[dict[str, Any]] = []
        for r in retest_rows:
            item = dict(r)
            due_dt = _parse_iso(item["retest_due_at"])
            item["needs_review"] = bool(item["needs_review"])
            item["retest_ready"] = bool(due_dt is None or ts_dt >= due_dt)
            pending_retests.append(item)

        lesson_ids = {
            int(r[0]) for r in self.conn.execute("SELECT concept_id FROM lessons").fetchall()
        }
        quiz_counts = {
            int(r[0]): int(r[1])
            for r in self.conn.execute(
                "SELECT concept_id, COUNT(*) FROM quiz_items GROUP BY concept_id"
            ).fetchall()
        }
        card_counts = {
            int(r[0]): int(r[1])
            for r in self.conn.execute(
                "SELECT concept_id, COUNT(*) FROM cards GROUP BY concept_id"
            ).fetchall()
        }

        topic_details: list[dict[str, Any]] = []
        for t in topics:
            concepts = self.list_concepts(t["slug"])
            for c in concepts:
                c["has_lesson"] = c["id"] in lesson_ids
                c["quiz_count"] = quiz_counts.get(c["id"], 0)
                c["cards_count"] = card_counts.get(c["id"], 0)
            facts = self.list_facts(t["slug"])
            topic_details.append(
                {
                    **t,
                    "facts_count": len(facts),
                    "concepts": concepts,
                }
            )

        return {
            "as_of": ts,
            "db_path": str(self.path),
            "due_cards_count": due_cards_count,
            "pending_retests": pending_retests,
            "topics": topic_details,
        }
