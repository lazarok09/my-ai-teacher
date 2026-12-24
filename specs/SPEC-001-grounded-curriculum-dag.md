# SPEC-001: Grounded Curriculum DAG & Phase 0 Audit

- **Status:** Implemented (v1) · v2 Planned
- **Empirical Anchors:** [`KESTIN-2025`](../docs/REFERENCES.md#2-llm-tutoring-rcts-pedagogical-alignment--failure-modes), [`LIU-2024`](../docs/REFERENCES.md#2-llm-tutoring-rcts-pedagogical-alignment--failure-modes), [`BJORK-2011`](../docs/REFERENCES.md#1-bjork--bjork--my-ai-teacherble-difficulties-disuse-theory--metacognition)
- **Implementation:** [db.py](../src/my_ai_teacher/db.py), [gate.py](../src/my_ai_teacher/gate.py), [cli.py](../src/my_ai_teacher/cli.py), [SKILL.md](../plugin/antigravity/skills/my-ai-teacher/SKILL.md)
- **Automated Tests:** [test_db_and_gate.py](../tests/test_db_and_gate.py)

---

## 1. Rationale

Harvard's *PS2 Pal* RCT (`KESTIN-2025`) achieved >2× median learning gains only because faculty pre-authored grounded step-by-step problem frameworks. Letting an LLM invent a prerequisite DAG purely from parametric memory causes cascading structural hallucinations (inverted prerequisites, ghost concepts, and missing beginner stepping stones) that novices cannot detect.

## 2. Normative Requirements

- **REQ-001.1 (Minimum Authoritative Grounding):** Before teaching begins on any new topic, `validate_dag` **MUST** require at least **2 distinct non-empty sources** recorded in the `facts` table. Lesson creation (`save_lesson`, `generate_lesson`), tutor chat (`send_chat`), assessment creation (`add_quiz_item`, `add_card`), and stage promotion (`promote_concept` without `force=True`) **MUST** deterministically enforce `validate_dag` and reject ungrounded or cyclic topics.
- **REQ-001.2 (Acyclic Prerequisite Graph):** Concept dependencies in `concept_prereqs` **MUST** form a valid Directed Acyclic Graph (DAG). `add_prereq` **MUST** reject self-loops (`concept == prereq`), and `validate_dag` **MUST** detect and reject any cycle (via deterministic DFS) and any orphan prerequisite reference.
- **REQ-001.3 (Topic Mode Separation):** Every topic **MUST** declare `mode ∈ {technical, general, exam_enem}` so downstream assessment rules enforce domain-appropriate construct validity.
- **REQ-001.4 (Confusable Group Tagging):** Concepts **MAY** declare a `confusable_group` string, and tutors **MUST** tag only genuinely confusable concept families to prevent harmful interleaving (`BRUNMAIR-2019`).
- **REQ-001.5 (Phase 0 Boundary Critic):** After `validate-dag` passes, the agent **SHOULD** spawn exactly one read-only critic on the **same model tier** (never weaker) to audit inverted prerequisites and missing stepping stones against `facts`.
- **REQ-001.6 (Recursive DAG Queries & Next-Node Resolver):** `TutorDB` **MUST** expose SQL `WITH RECURSIVE` queries (with cycle guards) for transitive upstream prerequisites (`prerequisite_chain`), transitive downstream dependents (`blocked_dependents`), and unlocked next concepts (`next_unlocked_concepts`, returning `unseen`/`mapped` concepts whose entire prerequisite chain has reached at least `transfer_1`).

## 3. Non-Goals / Forbidden Patterns

- **MUST NOT** auto-start lessons on unvalidated or single-source parametric syllabi.
- **MUST NOT** embed external vector DBs or Neo4j stacks for solo curriculum tracking (ADR-01).

## 4. Data & CLI Contracts

```bash
my-ai-teacher init-topic --slug <slug> --title "<Title>" --mode <technical|general|exam_enem>
my-ai-teacher add-fact --topic <slug> --source "<Source>" --claim "<Claim>" [--url "<URL>"]
my-ai-teacher add-concept --topic <slug> --slug <c> --title "<Title>" [--prereq <p>] [--confusable-group <g>]
my-ai-teacher validate-dag --topic <slug>   # exit 0 iff ok == true
my-ai-teacher prereq-chain --topic <slug> --concept <c>
my-ai-teacher next-concept --topic <slug>
```

## 5. Acceptance Criteria

- [x] `validate_dag` returns `ok=False` when fewer than 2 distinct sources exist (`test_dag_requires_two_distinct_grounded_sources`).
- [x] `validate_dag` returns `ok=False` and reports cycle path when A → B → A exists (`test_dag_rejects_cycles`).
- [x] `cli.py validate-dag` exits with status `0` on valid grounded DAG (`test_cli_end_to_end_commands`).
- [x] Recursive CTE queries return multi-hop `prerequisite_chain`, `blocked_dependents`, and `next_unlocked_concepts` safely even on cyclic graphs (`test_sqlite_upgrades.py`).

## 6. Planned v2 Extensions (To Be Implemented)

- **`import-syllabus` CLI command:** Parse local Markdown/textbook TOC files into candidate `facts` + concept nodes with deterministic validation before DB write.
