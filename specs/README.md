# Spec-Driven Development Index (`specs/`)

This directory defines the **normative engineering and pedagogical specifications** for `my-ai-teacher`. Every requirement uses RFC-2119 keywords (`MUST`, `MUST NOT`, `SHOULD`, `MAY`), cites its empirical justification in [docs/REFERENCES.md](../docs/REFERENCES.md), and maps directly to implementation files and automated verification tests.

> **Spec-Driven Rule:** Before adding or modifying any pedagogical invariant, database contract, FSRS formula, quiz validation rule, or harness installer target, update or create the corresponding `SPEC-NNN` document first, write failing tests matching its Acceptance Criteria, then implement.

---

## Specification Index & Traceability Matrix

| Spec | Title | Status | Empirical Anchors | Implementation | Automated Proof |
|---|---|---|---|---|---|
| [SPEC-001](./SPEC-001-grounded-curriculum-dag.md) | Grounded Curriculum DAG & Phase 0 Audit | **Implemented** *(v1; PDF/TOC import planned)* | `KESTIN-2025`, `LIU-2024`, `BJORK-2011` | [db.py](../src/my_ai_teacher/db.py), [gate.py](../src/my_ai_teacher/gate.py), [SKILL.md](../plugin/antigravity/skills/my-ai-teacher/SKILL.md) | [test_db_and_gate.py](../tests/test_db_and_gate.py) |
| [SPEC-002](./SPEC-002-adaptive-scaffolding-loop.md) | Adaptive I-PS/PS-I Scaffolding & Boundary Critics | **Implemented** *(v1; session telemetry planned)* | `BASTANI-2025`, `ASHMAN-2020`, `SINHA-2021`, `BISRA-2018`, `YASIR-2026`, `SODERSTROM-2015`, `WANG-2024` | [SKILL.md](../plugin/antigravity/skills/my-ai-teacher/SKILL.md), [rubrics.md](../plugin/antigravity/skills/my-ai-teacher/references/rubrics.md), [gate.py](../src/my_ai_teacher/gate.py), [db.py](../src/my_ai_teacher/db.py) | [test_db_and_gate.py](../tests/test_db_and_gate.py) |
| [SPEC-003](./SPEC-003-decoupled-two-track-memory.md) | Decoupled Two-Track Memory (Track A FSRS-5 vs. Track B Transfer) | **Implemented** *(v1; JSON export/import backup planned)* | `BJORK-1992`, `YE-2022`, `DUNLOSKY-2013`, `BUTLER-2011`, `MAURYA-2025` | [fsrs.py](../src/my_ai_teacher/fsrs.py), [db.py](../src/my_ai_teacher/db.py), [cli.py](../src/my_ai_teacher/cli.py) | [test_fsrs.py](../tests/test_fsrs.py), [test_db_and_gate.py](../tests/test_db_and_gate.py) |
| [SPEC-004](./SPEC-004-refutational-assessment-ui.md) | Localhost Refutational Assessment & Selective Interleaving UI | **Implemented** *(v1; open-response Track B form & browser E2E planned)* | `ROEDIGER-2005`, `RODRIGUEZ-2005`, `BUTLER-2008`, `BUTLER-2011`, `BRUNMAIR-2019`, `ROHRER-2020`, `BALEPUR-2024` | [server.py](../src/my_ai_teacher/server.py), [web_ui.py](../src/my_ai_teacher/web_ui.py), [gate.py](../src/my_ai_teacher/gate.py), [quiz-guidelines.md](../plugin/antigravity/skills/my-ai-teacher/references/quiz-guidelines.md) | [test_db_and_gate.py](../tests/test_db_and_gate.py), [test_server.py](../tests/test_server.py) |
| [SPEC-005](./SPEC-005-multi-harness-portability.md) | Self-Sufficient Packaging & Multi-Harness Replication | **Implemented** *(v1; `doctor` command planned)* | `RED_TEAM_DECISIONS` (ADR-01, ADR-08) | [install.sh](../install.sh), [pyproject.toml](../pyproject.toml), [plugin.json](../plugin/antigravity/plugin.json), [scripts/my-ai-teacher](../plugin/antigravity/skills/my-ai-teacher/scripts/my-ai-teacher) | [test_install.py](../tests/test_install.py) |
| [SPEC-006](./SPEC-006-web-classroom-and-mcp-bridge.md) | Localhost Web Classroom, Structured Lessons & Antigravity MCP Bridge | **Implemented** *(v1)* | `KESTIN-2025`, `ASHMAN-2020`, `BISRA-2018`, `CHI-2014`, `YASIR-2026` | [db.py](../src/my_ai_teacher/db.py), [mcp_server.py](../src/my_ai_teacher/mcp_server.py), [tutor_bridge.py](../src/my_ai_teacher/tutor_bridge.py), [server.py](../src/my_ai_teacher/server.py), [web_ui.py](../src/my_ai_teacher/web_ui.py), [mcp_config.json](../plugin/antigravity/mcp_config.json) | [test_mcp_and_classroom.py](../tests/test_mcp_and_classroom.py) |

---

## Planned Next Specs (Roadmap — Ready to Implement via SATDD)

Each specification below includes a **"Planned v2 Extensions"** section listing concrete, bounded enhancements ready for test-first implementation:
1. **`SPEC-001 v2`**: Local PDF/Markdown syllabus extractor helper (`import-syllabus`) to ground `facts` directly from textbooks or course outlines.
2. **`SPEC-003 v2`**: Portable SQLite backup/restore (`export-snapshot` / `import-snapshot`) for syncing study history across machines without cloud lock-in.
3. **`SPEC-004 v2`**: Constructive free-response / code-rubric submission tab inside the localhost UI (raising Track B web UX to ICAP *Constructive*) + headless browser E2E test.
4. **`SPEC-005 v2`**: `my-ai-teacher doctor` command validating Python version, SQLite WAL health, symlink targets, and `$PATH` readiness across harnesses.
