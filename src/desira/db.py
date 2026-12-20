"""Single-source SQLite (WAL) persistence for desira.

Strictly separates Track A (stationary atomic FSRS-5 cards) from Track B
(constructive attempts, transfer checks, and refutational quizzes).
"""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from desira.fsrs import CardState, Rating, review_card as fsrs_review
from desira.gate import (
    VALID_STAGES,
    ValidationError,
    validate_concept_promotion,
    validate_quiz_item,
)

VALID_TOPIC_MODES = ("technical", "general", "exam_enem")
VALID_TRACKS = ("self_explain", "guided", "transfer", "quiz", "retest")
VALID_CONFIDENCES = ("guess", "unsure", "sure")


def default_db_path() -> Path:
    env_path = os.environ.get("DESIRA_DB")
    if env_path:
        return Path(env_path).expanduser()
    return Path.home() / ".local" / "share" / "desira" / "tutor.db"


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
"""


class TutorDB:
    def __init__(self, path: Path | str | None = None) -> None:
        self.path = Path(path) if path is not None else default_db_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.path), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.executescript(SCHEMA_SQL)
        self.conn.commit()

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
        now: datetime | None = None,
    ) -> dict[str, Any]:
        topic = self._topic_row(topic_slug)
        ts = _iso(_utc_now(now))
        self.conn.execute(
            """
            INSERT INTO concepts (topic_id, slug, title, confusable_group, updated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (topic["id"], slug.strip(), title.strip(), confusable_group.strip(), ts),
        )
        self.conn.commit()
        for prereq_slug in prereqs or []:
            self.add_prereq(topic_slug, slug.strip(), prereq_slug.strip())
        return self.get_concept(topic_slug, slug.strip())

    def add_prereq(self, topic_slug: str, concept_slug: str, prereq_slug: str) -> None:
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
            SELECT p.slug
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
        return data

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
        elif confidence != "guess" and track in ("retest", "transfer"):
            needs_review = 0
            retest_due_at = None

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
        self, topic_slug: str, concept_slug: str | None = None, limit: int = 50
    ) -> list[dict[str, Any]]:
        if concept_slug:
            c = self._concept_row(topic_slug, concept_slug)
            rows = self.conn.execute(
                "SELECT * FROM attempts WHERE concept_id = ? ORDER BY id ASC LIMIT ?",
                (c["id"], limit),
            ).fetchall()
        else:
            topic = self._topic_row(topic_slug)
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
        self, topic_slug: str | None = None, interleaved_only: bool = False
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
            SELECT q.*, c.slug AS concept_slug, t.slug AS topic_slug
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

        correct_index = int(row["correct_index"])
        passed = selected_index == correct_index
        chosen_text = options[selected_index]
        refutation = "" if passed else refutations.get(str(selected_index), "")

        failure_note = (
            f"Selected distractor [{selected_index}]: {refutation}" if not passed else ""
        )
        attempt_id = self.log_attempt(
            topic_slug=row["topic_slug"],
            concept_slug=row["concept_slug"],
            track="quiz",
            prompt=row["question"],
            user_answer=chosen_text,
            passed=passed,
            confidence=confidence,
            failure_note=failure_note,
            now=now,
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
        }

    # ---- Overview / Dashboard ----

    def status_summary(self, now: datetime | None = None) -> dict[str, Any]:
        ts = _iso(_utc_now(now))
        topics = self.list_topics()
        due = self.due_cards(now=now, limit=100)
        retests = self.conn.execute(
            """
            SELECT c.slug AS concept_slug, c.title, c.retest_due_at, t.slug AS topic_slug
            FROM concepts c
            JOIN topics t ON t.id = c.topic_id
            WHERE c.retest_due_at IS NOT NULL OR c.needs_review = 1
            ORDER BY c.retest_due_at ASC
            """
        ).fetchall()

        topic_details: list[dict[str, Any]] = []
        for t in topics:
            concepts = self.list_concepts(t["slug"])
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
            "due_cards_count": len(due),
            "pending_retests": [dict(r) for r in retests],
            "topics": topic_details,
        }
