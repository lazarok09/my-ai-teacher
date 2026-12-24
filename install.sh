#!/usr/bin/env bash
set -euo pipefail

# Self-sufficient, idempotent installer for my-ai-teacher across AI harnesses:
#   antigravity  -> ~/.gemini/config/plugins/my-ai-teacher
#   agents       -> ~/.agents/skills/my-ai-teacher   (Codex / OpenCode / Gemini CLI / shared)
#   claude       -> ~/.claude/skills/my-ai-teacher   (Claude Code)
#   cursor       -> ~/.cursor/skills/my-ai-teacher   (Cursor)
#   cli          -> ~/.local/bin/my-ai-teacher       (always installed for all targets)
#   all          -> installs CLI + all harness integrations

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLUGIN_SRC="${REPO_ROOT}/plugin/antigravity"
SKILL_SRC="${PLUGIN_SRC}/skills/my-ai-teacher"
CLI_SRC="${SKILL_SRC}/scripts/my-ai-teacher"

TARGET="antigravity"
TARGET_HOME="${HOME}"
UNINSTALL=0
DRY_RUN=0

usage() {
  cat <<'EOF'
Usage: ./install.sh [OPTIONS]

Options:
  --target <name>   Harness target: antigravity | agents | claude | cursor | cli | all
                    (default: antigravity)
  --home <dir>      Override home directory (default: $HOME)
  --uninstall       Remove my-ai-teacher symlinks (preserves SQLite study DB!)
  --dry-run         Print actions without making changes
  -h, --help        Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      TARGET="${2:-}"
      shift 2
      ;;
    --home)
      TARGET_HOME="${2:-}"
      shift 2
      ;;
    --uninstall)
      UNINSTALL=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

case "${TARGET}" in
  antigravity|agents|claude|cursor|cli|all) ;;
  *)
    echo "Invalid --target '${TARGET}'. Expected: antigravity | agents | claude | cursor | cli | all" >&2
    exit 2
    ;;
esac

check_python() {
  if ! command -v python3 >/dev/null 2>&1; then
    echo "Error: python3 (>= 3.12) is required." >&2
    exit 1
  fi
  python3 -c 'import sys; assert sys.version_info >= (3, 12), f"Python >= 3.12 required, found {sys.version}"'
}

link_path() {
  local src="$1"
  local dst="$2"
  if [[ "${DRY_RUN}" -eq 1 ]]; then
    echo "[dry-run] ln -sfn ${src} ${dst}"
    return
  fi
  mkdir -p "$(dirname "${dst}")"
  ln -sfn "${src}" "${dst}"
  echo "linked: ${dst} -> ${src}"
}

unlink_if_symlink() {
  local dst="$1"
  if [[ -L "${dst}" ]]; then
    if [[ "${DRY_RUN}" -eq 1 ]]; then
      echo "[dry-run] rm ${dst}"
      return
    fi
    rm -f "${dst}"
    echo "removed: ${dst}"
  fi
}

if [[ "${UNINSTALL}" -eq 1 ]]; then
  unlink_if_symlink "${TARGET_HOME}/.local/bin/my-ai-teacher"
  unlink_if_symlink "${TARGET_HOME}/.gemini/config/plugins/my-ai-teacher"
  unlink_if_symlink "${TARGET_HOME}/.agents/skills/my-ai-teacher"
  unlink_if_symlink "${TARGET_HOME}/.claude/skills/my-ai-teacher"
  unlink_if_symlink "${TARGET_HOME}/.cursor/skills/my-ai-teacher"
  echo "Uninstall complete. Study database preserved at ${TARGET_HOME}/.local/share/my-ai-teacher/tutor.db"
  exit 0
fi

check_python

if [[ "${DRY_RUN}" -eq 0 ]]; then
  chmod +x "${CLI_SRC}"
fi

# Always install CLI wrapper
link_path "${CLI_SRC}" "${TARGET_HOME}/.local/bin/my-ai-teacher"

if [[ "${TARGET}" == "antigravity" || "${TARGET}" == "all" ]]; then
  link_path "${PLUGIN_SRC}" "${TARGET_HOME}/.gemini/config/plugins/my-ai-teacher"
fi

if [[ "${TARGET}" == "agents" || "${TARGET}" == "all" ]]; then
  link_path "${SKILL_SRC}" "${TARGET_HOME}/.agents/skills/my-ai-teacher"
fi

if [[ "${TARGET}" == "claude" || "${TARGET}" == "all" ]]; then
  link_path "${SKILL_SRC}" "${TARGET_HOME}/.claude/skills/my-ai-teacher"
fi

if [[ "${TARGET}" == "cursor" || "${TARGET}" == "all" ]]; then
  link_path "${SKILL_SRC}" "${TARGET_HOME}/.cursor/skills/my-ai-teacher"
fi

# Bootstrap SQLite DB and verify CLI works from outside the repo
if [[ "${DRY_RUN}" -eq 0 ]]; then
  HOME="${TARGET_HOME}" "${TARGET_HOME}/.local/bin/my-ai-teacher" status >/dev/null
  echo "SQLite DB ready at ${TARGET_HOME}/.local/share/my-ai-teacher/tutor.db"
fi

echo "Done! Ensure '${TARGET_HOME}/.local/bin' is on your PATH."
