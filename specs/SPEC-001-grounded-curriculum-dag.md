# SPEC-001: Grounded Curriculum DAG & Phase 0 Audit

- **Status:** Implemented (v1) · v2 Planned
- **Empirical Anchors:** [`KESTIN-2025`](../docs/REFERENCES.md#2-llm-tutoring-rcts-pedagogical-alignment--failure-modes), [`LIU-2024`](../docs/REFERENCES.md#2-llm-tutoring-rcts-pedagogical-alignment--failure-modes), [`BJORK-2011`](../docs/REFERENCES.md#1-bjork--bjork--desirable-difficulties-disuse-theory--metacognition)
- **Implementation:** [db.py](../src/desira/db.py), [gate.py](../src/desira/gate.py), [cli.py](../src/desira/cli.py), [SKILL.md](../plugin/antigravity/skills/desira/SKILL.md)
- **Automated Tests:** [test_db_and_gate.py](../tests/test_db_and_gate.py)

---

## 1. Rationale

Harvard's *PS2 Pal* RCT (`KESTIN-2025`) achieved >2× median learning gains only because faculty pre-authored grounded step-by-step problem frameworks. Letting an LLM invent a prerequisite DAG purely from parametric memory causes cascading structural hallucinations (inverted prerequisites, ghost concepts, and missing beginner stepping stones) that novices cannot detect.

## 2. Normative Requirements

- **REQ-001.1 (Minimum Authoritative Grounding):** Before teaching begins on any new topic, `validate_dag` **MUST** require at least **2 distinct non-empty sources** recorded in the `facts` table.
- **REQ-001.2 (Acyclic Prerequisite Graph):** Concept dependencies in `concept_prereqs` **MUST** form a valid Directed Acyclic Graph (DAG). `validate_dag` **MUST** detect and reject any cycle (via deterministic DFS) and any orphan prerequisite reference.
- **REQ-001.3 (Topic Mode Separation):** Every topic **MUST** declare `mode ∈ {technical, general, exam_enem}` so downstream assessment rules enforce domain-appropriate construct validity.
- **REQ-001.4 (Confusable Group Tagging):** Concepts **MAY** declare a `confusable_group` string, and tutors **MUST** tag only genuinely confusable concept families to prevent harmful interleaving (`BRUNMAIR-2019`).
- **REQ-001.5 (Phase 0 Boundary Critic):** After `validate-dag` passes, the agent **SHOULD** spawn exactly one read-only critic on the **same model tier** (never weaker) to audit inverted prerequisites and missing stepping stones against `facts`.

## 3. Non-Goals / Forbidden Patterns

- **MUST NOT** auto-start lessons on unvalidated or single-source parametric syllabi.
- **MUST NOT** embed external vector DBs or Neo4j stacks for solo curriculum tracking (ADR-01).

## 4. Data & CLI Contracts

```bash
desira init-topic --slug <slug> --title "<Title>" --mode <technical|general|exam_enem>
desira add-fact --topic <slug> --source "<Source>" --claim "<Claim>" [--url "<URL>"]
desira add-concept --topic <slug> --slug <c> --title "<Title>" [--prereq <p>] [--confusable-group <g>]
desira validate-dag --topic <slug>   # exit 0 iff ok == true
```

## 5. Acceptance Criteria

- [x] `validate_dag` returns `ok=False` when fewer than 2 distinct sources exist (`test_dag_requires_two_distinct_grounded_sources`).
- [x] `validate_dag` returns `ok=False` and reports cycle path when A → B → A exists (`test_dag_rejects_cycles`).
- [x] `cli.py validate-dag` exits with status `0` on valid grounded DAG (`test_cli_end_to_end_commands`).

## 6. Planned v2 Extensions (To Be Implemented)

- **`import-syllabus` CLI command:** Parse local Markdown/textbook TOC files into candidate `facts` + concept nodes with deterministic validation before DB write.
- **Topological Next-Node Resolver (`next-concept`):** Return the next unlocked `unseen`/`mapped` concept whose prerequisites are all `transfer_1` or `mastered`.
