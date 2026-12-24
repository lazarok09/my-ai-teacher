# SPEC-005: Self-Sufficient Packaging & Multi-Harness Replication

- **Status:** Implemented (v1) · v2 Planned
- **Design Anchors:** [RED_TEAM_DECISIONS.md](../docs/RED_TEAM_DECISIONS.md) (ADR-01, ADR-08), [ARCHITECTURE.md](../docs/ARCHITECTURE.md)
- **Implementation:** [install.sh](../install.sh), [pyproject.toml](../pyproject.toml), [plugin.json](../plugin/antigravity/plugin.json), [scripts/my-ai-teacher](../plugin/antigravity/skills/my-ai-teacher/scripts/my-ai-teacher), [SKILL.md](../plugin/antigravity/skills/my-ai-teacher/SKILL.md)
- **Automated Tests:** [test_install.py](../tests/test_install.py)

---

## 1. Rationale

A personal learning system fails if it is locked to one IDE/agent harness or depends on fragile third-party binaries (`curl | sh` solo MCP servers). The repository **MUST** be a self-sufficient, auditable, zero-dependency package that replicates cleanly onto any Unix/WSL/macOS machine and plugs into any major agent harness with one idempotent command.

## 2. Normative Requirements

- **REQ-005.1 (Zero External Runtime Dependencies):** Everything under `src/my_ai_teacher/` **MUST** run on Python ≥ 3.12 standard library alone.
- **REQ-005.2 (One-Command Multi-Harness Installer):** `./install.sh` **MUST** support `--target <antigravity|agents|claude|cursor|cli|all>`, `--home <dir>`, `--dry-run`, and `--uninstall`:
  - `cli` (always included): links `~/.local/bin/my-ai-teacher`.
  - `antigravity`: links `~/.gemini/config/plugins/my-ai-teacher`.
  - `agents`: links `~/.agents/skills/my-ai-teacher` (Codex / OpenCode / Gemini CLI).
  - `claude`: links `~/.claude/skills/my-ai-teacher`.
  - `cursor`: links `~/.cursor/skills/my-ai-teacher`.
- **REQ-005.3 (Non-Destructive Uninstall):** `./install.sh --uninstall` **MUST** remove only `my-ai-teacher` symlinks and **MUST NEVER** delete the user's SQLite study database (`~/.local/share/my-ai-teacher/tutor.db`).
- **REQ-005.4 (Cross-OS Path Resolution):** The CLI wrapper `scripts/my-ai-teacher` **MUST** resolve symlinks portably across Linux, WSL, and macOS (via Python `os.path.realpath`, avoiding GNU-only `readlink -f`) so it works from any working directory.
- **REQ-005.5 (Harness-Agnostic Skill Text):** `SKILL.md` and `references/*.md` **MUST NOT** hardcode tool names exclusive to a single agent runtime and **MUST** remain progressive-disclosure only (zero `always_on` global rules polluting non-study sessions).

## 3. Acceptance Criteria

- [x] `./install.sh --home <tmp> --target all` creates all 5 valid symlinks, bootstraps SQLite, and executes `my-ai-teacher status` cleanly from outside the repo (`test_install_all_targets_and_bootstrap_sqlite`).
- [x] `./install.sh --home <tmp> --target claude` installs only CLI + Claude skill without touching Antigravity or Cursor (`test_install_single_target_is_scoped`).
- [x] `./install.sh --home <tmp> --uninstall` removes all symlinks while preserving `tutor.db` (`test_uninstall_removes_symlinks_without_deleting_sqlite_data`).

## 4. Planned v2 Extensions (To Be Implemented)

- **`my-ai-teacher doctor` Subcommand:** Checks Python version, SQLite WAL status, `$PATH` inclusion of `~/.local/bin`, and active harness symlinks in one diagnostic JSON report.
- **Windows Native PowerShell Installer (`install.ps1`):** Optional parity script for non-WSL Windows setups.
