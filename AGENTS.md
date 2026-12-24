# my-ai-teacher — Project Agent Instructions

This repository holds the `my-ai-teacher` learning engine, research documentation, and Antigravity CLI plugin.

## Core Design Invariants (Do Not Break)

1. **Zero external runtime dependencies**: `src/my_ai_teacher/` uses Python 3.12 standard library only (`sqlite3`, `http.server`, `json`, `math`, `datetime`, `unittest`). Do not add heavy runtime packages without explicit justification.
2. **Decoupled Two-Track Learning Math**:
   - **Track A (`cards` table + `fsrs.py`)**: FSRS-5 DSR scheduling applies **only** to stable, fixed atomic recall items. Never update FSRS stability/difficulty from dynamically generated chat turns or uncalibrated transfer quizzes.
   - **Track B (`attempts` + `quiz_items` tables)**: Handles constructive free-response/code transfer checks and selective interleaved quizzes. Failures here flag concepts for review without corrupting Track A FSRS curves.
3. **Localhost-only web server**: `server.py` MUST bind strictly to `127.0.0.1` (never `0.0.0.0`).
4. **Spec-Driven & Pedagogical Honesty**: Update the relevant spec under [specs/](specs/README.md) before changing behavior, keep citations linked in [docs/REFERENCES.md](docs/REFERENCES.md), and follow [docs/RED_TEAM_DECISIONS.md](docs/RED_TEAM_DECISIONS.md). Do not reintroduce rejected anti-patterns (per-turn verifier subagents, blanket Productive Failure for novices, fake BKT on chat turns, 5-option ENEM defaults for non-exam subjects, or static `file://` JSON shuttling).
5. **Test discipline**: Run `PYTHONPATH=src python3 -m unittest discover -s tests -v` before finalizing any change.
