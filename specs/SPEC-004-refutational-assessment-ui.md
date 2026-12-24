# SPEC-004: Localhost Refutational Assessment & Selective Interleaving UI

- **Status:** Implemented (v1) · v2 Planned
- **Empirical Anchors:** [`ROEDIGER-2005`](../docs/REFERENCES.md#4-psychometrics-refutational-assessment--spaced-repetition-math), [`RODRIGUEZ-2005`](../docs/REFERENCES.md#4-psychometrics-refutational-assessment--spaced-repetition-math), [`BUTLER-2008`](../docs/REFERENCES.md#4-psychometrics-refutational-assessment--spaced-repetition-math), [`BUTLER-2011`](../docs/REFERENCES.md#4-psychometrics-refutational-assessment--spaced-repetition-math), [`BRUNMAIR-2019`](../docs/REFERENCES.md#3-cognitive-load-scaffolding-self-explanation--interleaving), [`ROHRER-2020`](../docs/REFERENCES.md#3-cognitive-load-scaffolding-self-explanation--interleaving), [`BALEPUR-2024`](../docs/REFERENCES.md#4-psychometrics-refutational-assessment--spaced-repetition-math), [`CHI-2014`](../docs/REFERENCES.md#3-cognitive-load-scaffolding-self-explanation--interleaving)
- **Implementation:** [server.py](../src/my_ai_teacher/server.py), [web_ui.py](../src/my_ai_teacher/web_ui.py), [gate.py](../src/my_ai_teacher/gate.py), [quiz-guidelines.md](../plugin/antigravity/skills/my-ai-teacher/references/quiz-guidelines.md)
- **Automated Tests:** [test_db_and_gate.py](../tests/test_db_and_gate.py), [test_server.py](../tests/test_server.py)

---

## 1. Rationale

Multiple-choice testing carries a documented **Negative Testing Effect** (`ROEDIGER-2005`): exposing learners to plausible distractors implants false memories unless purged by **immediate corrective/refutational feedback** (`BUTLER-2008`). Eighty years of psychometric meta-analysis show **3 options** are optimal (`RODRIGUEZ-2005`); 5 options are justified only when literally practicing a 5-option standardized exam (`exam_enem`). Finally, static `file://` HTML pages cannot write to SQLite due to browser sandboxing (ADR-08).

## 2. Normative Requirements

- **REQ-004.1 (Option Count Enforcement):** `validate_quiz_item` **MUST** require exactly **3 options** when `exam_mode == "standard"` and exactly **5 options** when `exam_mode == "exam_enem"`.
- **REQ-004.2 (Mandatory Distractor Refutations):** Every distractor index (`idx != correct_index`) **MUST** have a non-empty refutation string in `refutations` explaining *why* that option is false (`BUTLER-2008`).
- **REQ-004.3 (Zero Key Leakage Before Submission):** `GET /api/quiz` **MUST NOT** include `correct_index`, `refutations`, or `explanation` in its JSON response.
- **REQ-004.4 (Pre-Feedback Confidence & Immediate Refutation):** `POST /api/quiz-answer` **MUST** require `confidence ∈ {guess, unsure, sure}`, persist the attempt immediately to SQLite, return the specific distractor refutation on error, set `false_positive_risk = True` on `(passed and confidence == "guess")`, and set `hypercorrection_retest_scheduled = True` on `(not passed and confidence == "sure")`.
- **REQ-004.5 (Selective Interleaving Filter & Mixing):** `GET /api/quiz?interleaved=1` **MUST** exclude `unseen` concepts, **MUST** only include concepts carrying a non-empty `confusable_group` or `interleaved_tag` (`BRUNMAIR-2019`), and **MUST** actively interleave items round-robin across distinct concepts (never serving them in blocked concept order when ≥ 2 concepts are available).
- **REQ-004.6 (Localhost-Only, CSRF-Hardened & XSS-Safe UI):** `create_server` **MUST** refuse any host outside `{"127.0.0.1", "localhost"}`, enforce a 1 MiB max JSON body, require `Content-Type: application/json` and localhost `Host`/`Origin`/`Sec-Fetch-Site` validation on `POST` endpoints to block cross-origin localhost CSRF, and render all user/item text in `web_ui.py` via `textContent` (never unsafe `innerHTML` interpolation).

## 3. Non-Goals / Forbidden Patterns

- **MUST NOT** implement a "choices-only blind solver" filter (invalidated by `BALEPUR-2024`).
- **MUST NOT** enforce rigid ±15% character-length linters that cause high false-rejection rates on technical caveats.
- **MUST NOT** batch feedback until the end of a long exam without per-item refutation.
- **MUST NOT** rely on static `file://` HTML + manual JSON export/import.

## 4. Acceptance Criteria

- [x] `create_server(..., host="0.0.0.0")` raises `ValueError` (`test_refuses_non_localhost_binding`).
- [x] `validate_quiz_item` rejects 4 options in standard mode and rejects missing distractor refutations (`test_quiz_validator_enforces_three_options_default_and_refutations`).
- [x] `GET /api/quiz` hides `correct_index` and `refutations`, while `POST /api/quiz-answer` returns immediate refutation + relapse/guess flags (`test_quiz_endpoint_hides_answer_key_and_returns_immediate_refutation`).
- [x] `POST /api/review` updates Track A FSRS state directly in SQLite (`test_fsrs_review_endpoint_persists_to_sqlite`).

## 5. Planned v2 Extensions (To Be Implemented)

- **Constructive Free-Response Tab in Localhost UI:** Allow submitting short open-ended explanations / code snippets directly in the browser (ICAP *Constructive*) saved as Track B `attempts` for CLI/agent review.
- **Headless Browser E2E Test:** Automated DOM interaction test verifying tab navigation, button disable states, confidence selection, and immediate feedback rendering.
