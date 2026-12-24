# SPEC-002: Adaptive I-PS/PS-I Scaffolding & Boundary Critics

- **Status:** Implemented (v1) · v2 Planned
- **Empirical Anchors:** [`BASTANI-2025`](../docs/REFERENCES.md#2-llm-tutoring-rcts-pedagogical-alignment--failure-modes), [`ASHMAN-2020`](../docs/REFERENCES.md#3-cognitive-load-scaffolding-self-explanation--interleaving), [`SINHA-2021`](../docs/REFERENCES.md#3-cognitive-load-scaffolding-self-explanation--interleaving), [`BISRA-2018`](../docs/REFERENCES.md#3-cognitive-load-scaffolding-self-explanation--interleaving), [`YASIR-2026`](../docs/REFERENCES.md#2-llm-tutoring-rcts-pedagogical-alignment--failure-modes), [`SODERSTROM-2015`](../docs/REFERENCES.md#1-bjork--bjork--my-ai-teacherble-difficulties-disuse-theory--metacognition), [`WANG-2024`](../docs/REFERENCES.md#2-llm-tutoring-rcts-pedagogical-alignment--failure-modes), [`BJORK-2013`](../docs/REFERENCES.md#1-bjork--bjork--my-ai-teacherble-difficulties-disuse-theory--metacognition)
- **Implementation:** [SKILL.md](../plugin/antigravity/skills/my-ai-teacher/SKILL.md), [rubrics.md](../plugin/antigravity/skills/my-ai-teacher/references/rubrics.md), [gate.py](../src/my_ai_teacher/gate.py), [db.py](../src/my_ai_teacher/db.py)
- **Automated Tests:** [test_db_and_gate.py](../tests/test_db_and_gate.py)

---

## 1. Rationale

Unguarded LLMs create a **Crutch Effect** (`BASTANI-2025`, -17% unassisted exam performance), while blanket *Productive Failure* overloads zero-schema novices (`ASHMAN-2020`, `KIRSCHNER-2006`, `SINHA-2021` boundary conditions) and per-turn multi-agent verification degrades strong models by 4–6pp (`YASIR-2026`). Effective tutoring requires **adaptive, fading scaffolding** with **boundary-only same-tier auditing** and **observable mastery gates** (`SODERSTROM-2015`).

## 2. Normative Requirements

- **REQ-002.1 (Novice I-PS Default):** For unseen concepts without mastered schemas, instruction **MUST** follow **I-PS**: 3-sentence plain-language mental map → 1 concrete worked example (*Never-Vague*) → 1 verified causal self-explanation → faded practice → independent constructive transfer.
- **REQ-002.2 (Self-Explanation Fade-Out):** The database **MUST** track `auto_explain_streak` per concept. Passing 2 consecutive non-guess `self_explain` attempts **MUST** set `auto_explain_faded = True`, signaling both the Web Classroom UI (collapsing/fading the self-explanation card) and the tutor prompt to stop prompting self-explanation and avoid the Expertise Reversal Effect (`BISRA-2018`).
- **REQ-002.3 (Selective Productive Failure):** Problem-solving before instruction (**PS-I**) **MUST** only be triggered when the concept is flagged `counterintuitive = 1`, all prerequisites are `transfer_1`/`mastered`, the concept is in `unseen`/`mapped`, and `ps_i_turns < 2` (hard-capped at **2 turns** before consolidation per `SINHA-2021`, `BJORK-2011`).
- **REQ-002.4 (Anti-Crutch & Anti-Fatigue Balance):** On a first learner error, the tutor **MUST NOT** dump the full solution; it **MUST** use the 3-tier hint ladder (`rubrics.md`). However, if the learner explicitly types `/example`, the tutor **MUST** provide a clean worked example immediately followed by a fresh isomorphic problem.
- **REQ-002.5 (Zero Per-Turn Verifier / Boundary-Only Critic):** The tutor **MUST NOT** invoke a verifier subagent on normal turns (`YASIR-2026`). A same-tier read-only critic **MAY** only run at two boundaries: Phase 0 (`CURRICULUM-AUDIT`) and concept closure (`MASTERY-GATE`).
- **REQ-002.6 (Observable Mastery Promotion Gate):** `validate_concept_promotion(..., "mastered")` **MUST** evaluate **all** concept attempts without silent row-limit truncation and **MUST** block promotion unless:
  1. The topic passes `validate_dag` (≥ 2 distinct grounded sources and acyclic DAG).
  2. All prerequisites have reached at least `transfer_1`.
  3. At least **2 passed, non-guess** (`confidence != "guess"`) `transfer` attempts are logged.
  4. `needs_review == 0` and `retest_due_at is None` (where a 24h hypercorrection `retest_due_at` **MUST NOT** clear before `now >= retest_due_at`, and **MAY** be cleared once `now >= retest_due_at` by a passing non-guess `retest`, `transfer`, or post-delay Web Classroom quiz attempt).

## 3. Non-Goals / Forbidden Patterns

- **MUST NOT** accept vague self-reports (*"makes sense"* / *"entendi"*) as mastery (`BJORK-2013`).
- **MUST NOT** roleplay a fake "confused student" (Protégé persona collapse); use direct rubric-based Feynman teach-back instead.
- **MUST NOT** run classical BKT posteriors over noisy LLM-graded open chat turns (ADR-04).

## 4. Acceptance Criteria

- [x] `auto_explain_faded` flips to `True` after 2 consecutive non-guess `self_explain` passes (`test_auto_explain_fade_out_after_two_consecutive_passes`).
- [x] `validate_concept_promotion` rejects `"mastered"` when passed transfer had `confidence="guess"` (`test_mastery_promotion_requires_two_non_guess_unaided_transfers`).
- [x] `validate_concept_promotion` rejects `"mastered"` when an unresolved high-confidence error exists (`test_high_confidence_error_flags_retest_and_blocks_mastery_until_resolved`).

## 5. Planned v2 Extensions (To Be Implemented)

- **Executable Verification Hook (`verify-code`):** Optional command allowing technical transfer attempts to attach real `pytest`/Python/`sympy` exit codes as objective proof before calling `log-attempt`.
- **Micro-Session Turn Counter:** Lightweight CLI helper summarizing active session attempts and generating a clean handoff note after 15–25 turns.
