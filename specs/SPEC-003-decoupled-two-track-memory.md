# SPEC-003: Decoupled Two-Track Memory (Track A FSRS-5 vs. Track B Transfer)

- **Status:** Implemented (v1) · v2 Planned
- **Empirical Anchors:** [`BJORK-1992`](../docs/REFERENCES.md#1-bjork--bjork--my-ai-teacherble-difficulties-disuse-theory--metacognition), [`YE-2022`](../docs/REFERENCES.md#4-psychometrics-refutational-assessment--spaced-repetition-math), [`DUNLOSKY-2013`](../docs/REFERENCES.md#3-cognitive-load-scaffolding-self-explanation--interleaving), [`BUTLER-2011`](../docs/REFERENCES.md#4-psychometrics-refutational-assessment--spaced-repetition-math), [`MAURYA-2025`](../docs/REFERENCES.md#2-llm-tutoring-rcts-pedagogical-alignment--failure-modes)
- **Reference Codebase:** [open-spaced-repetition/fsrs4anki](https://github.com/open-spaced-repetition/fsrs4anki) · [py-fsrs](https://github.com/open-spaced-repetition/py-fsrs)
- **Implementation:** [fsrs.py](../src/my_ai_teacher/fsrs.py), [db.py](../src/my_ai_teacher/db.py), [cli.py](../src/my_ai_teacher/cli.py)
- **Automated Tests:** [test_fsrs.py](../tests/test_fsrs.py), [test_db_and_gate.py](../tests/test_db_and_gate.py)

---

## 1. Rationale

Under Bjork & Bjork's *New Theory of Disuse* (`BJORK-1992`), spacing maximizes long-term **Storage Strength** by triggering retrieval when **Retrieval Strength** has declined near a target threshold ($R \approx 0.90$). FSRS-5 (`YE-2022`) formalizes this via the DSR model ($D, S, R$), **but mathematically assumes a stationary memory target**. Feeding uncalibrated, freshly generated LLM transfer problems into FSRS injects unmodeled item-difficulty noise $\Delta D_{\text{item}}$ that corrupts $D$ and $S$. Therefore, the memory engine **MUST** decouple stationary recall (Track A) from varied constructive transfer (Track B).

## 2. Normative Requirements

- **REQ-003.1 (Pure FSRS-5 DSR Implementation):** `fsrs.py` **MUST** implement FSRS-5 with zero external runtime dependencies, clamping difficulty $D \in [1.0, 10.0]$ with mean reversion, enforcing $S \ge 0.1$, satisfying $R(t = S, S) \approx 0.90$, applying the short-term same-day formula $S' = S \cdot e^{w_{17}(G - 3 + w_{18})}$ for all ratings (including `AGAIN`) when `elapsed < 1.0` (with floor $\max(S', S)$ for $G \ge 3$), and counting `lapses` strictly when forgetting a `review` card (not on initial `reps == 0` learning).
- **REQ-003.2 (Strict Track A Isolation):** Only `review_card(card_id, rating)` (ratings `1..4`) **MUST** mutate `cards.stability`, `cards.difficulty`, `cards.reps`, `cards.lapses`, or `cards.due_at`.
- **REQ-003.3 (Strict Track B Non-Corruption):** Logging any Track B `attempt` (`self_explain`, `guided`, `transfer`, `quiz`, `retest`)—including failures—**MUST NOT** alter any column in `cards`. Failures **MUST** flag `concepts.needs_review = 1` instead.
- **REQ-003.4 (High-Confidence Relapse Guard):** Any failed Track B attempt with `confidence == "sure"` **MUST** set `concepts.retest_due_at = now + 24h` to counter post-hypercorrection error relapse (`BUTLER-2011`). Passing attempts prior to `retest_due_at` **MUST NOT** prematurely clear `retest_due_at`; passing non-guess attempts at or after `retest_due_at` **MUST** clear both `retest_due_at` and `needs_review`.
- **REQ-003.5 (Verbatim Error Persistence):** `attempts` **MUST** persist `user_answer_verbatim` plus an optional human-readable `failure_note`, and **MUST NOT** automatically feed LLM-invented misconception taxonomy labels back into distractor generators (`MAURYA-2025`).
- **REQ-003.6 (Single-Source Local Persistence & Concurrency):** All state **MUST** live in one SQLite database configured with `PRAGMA journal_mode=WAL`, `PRAGMA synchronous=NORMAL`, `PRAGMA busy_timeout=5000`, and `PRAGMA foreign_keys=ON` so concurrent CLI, localhost HTTP server, and MCP server processes do not fail with transient lock errors.
- **REQ-003.7 (Explicit Secondary Indexes):** The SQLite schema **MUST** declare explicit secondary indexes on `cards(due_at)`, `cards(concept_id, due_at)`, `attempts(concept_id, track, id)`, `chat_messages(concept_id, id)`, `concept_prereqs(prereq_id, concept_id)`, `facts(topic_id)`, `quiz_items(concept_id)`, and a partial index on pending retests (`concepts(retest_due_at) WHERE retest_due_at IS NOT NULL OR needs_review = 1`).
- **REQ-003.8 (Read-Only Native FTS5 Full-Text Search):** `TutorDB` **MUST** maintain a native SQLite `FTS5` index (`my_ai_teacher_fts`, tokenizer `unicode61 remove_diacritics 2`) synchronized via triggers across `facts`, `lessons`, `chat_messages`, and `attempts` (including cascade cleanup on `topics`/`concepts` deletes and idempotent backfill for pre-existing databases). Full-text queries **MUST** sanitize syntax-breaking tokens safely, support filtering by topic, concept, entity type, and `failed_only=True` (recurring errors), and **MUST NEVER** mutate Track A FSRS state.

## 3. Acceptance Criteria

- [x] First review intervals strictly increase `Again < Hard < Good < Easy` (`test_first_review_intervals_increase_with_rating`).
- [x] Repeated spaced `Good` reviews monotonically grow stability (`test_stability_grows_across_successful_spaced_reviews`).
- [x] `Again` reduces stability and increments lapses while keeping $D \in [1, 10]$ (`test_lapse_reduces_stability_and_increments_lapses`, `test_difficulty_stays_clamped_within_bounds`).
- [x] `retrievability(S, S) == 0.9` within 4 decimal places (`test_retrievability_matches_target_at_stability_interval`).
- [x] Failing Track B transfer and quiz attempts leaves Track A card `stability` and `difficulty` completely unchanged while flagging `needs_review = 1` (`test_track_b_failure_never_corrupts_track_a_fsrs_state`).
- [x] Concurrent multi-connection writes succeed under `busy_timeout=5000`, secondary indexes are used by SQLite query plans, and FTS5 search handles diacritics, special characters, upserts, cascade deletes, and pre-existing DB backfill (`test_sqlite_upgrades.py`).

## 4. Planned v2 Extensions (To Be Implemented)

- **Portable JSON Snapshot (`export-snapshot` / `import-snapshot`):** Lossless export/import of topics, concepts, cards, and attempts for moving study history across laptops/WSL instances.
- **Review Log History Table (`card_reviews`):** Persist timestamped `(card_id, rating, elapsed_days)` rows so personal FSRS weights can optionally be refitted after ≥400 reviews.
