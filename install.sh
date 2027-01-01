#!/usr/bin/env bash
set -euo pipefail

# canon-scout Cross-Agent Installer (macOS / Linux / WSL / Git Bash)
# Installs the single canonical skill from skills/canon-scout into:
#   - Claude Code:      .claude/skills/canon-scout   (or ~/.claude/skills/canon-scout)
#   - OpenAI Codex CLI: .agents/skills/canon-scout   (or ~/.codex/skills/canon-scout)
#   - Antigravity:      .agent/skills/canon-scout    (or ~/.gemini/config/skills/canon-scout)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_SKILL_DIR="${SCRIPT_DIR}/skills/canon-scout"
SOURCE_AGENT_FILE="${SCRIPT_DIR}/agents/canon-scout.md"

DO_CLAUDE=false
DO_CODEX=false
DO_AGY=false
SCOPE="local"
MODE="symlink"
WITH_AGENT=false
FORCE=false
DRY_RUN=false
TARGET_ROOT="$(pwd)"

usage() {
  cat <<'EOF'
Usage: ./install.sh [TARGETS] [OPTIONS]

Targets (choose at least one):
  --claude          Install for Claude Code (.claude/skills/canon-scout)
  --codex           Install for OpenAI Codex CLI (.agents/skills/canon-scout or ~/.codex/skills/canon-scout)
  --agy             Install for Antigravity (.agent/skills/canon-scout or ~/.gemini/config/skills/canon-scout)
  --all             Install for Claude Code, Codex CLI, and Antigravity

Options:
  --local           Install into current project directory (default)
  --global          Install into user home directories (~/.claude, ~/.codex, ~/.gemini/config)
  --target <dir>    Override local project root directory (implies --local)
  --symlink         Create symlinks for instant `git pull` updates (default)
  --copy            Copy files instead of symlinking
  --with-agent      Also install Claude Code isolated sub-agent (agents/canon-scout.md)
  --force           Overwrite existing installations without prompting
  --dry-run         Print planned operations without modifying the filesystem
  -h, --help        Show this help message

Examples:
  ./install.sh --all --local --with-agent
  ./install.sh --claude --global --with-agent
  ./install.sh --codex --agy --local --copy
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --claude) DO_CLAUDE=true; shift ;;
    --codex) DO_CODEX=true; shift ;;
    --agy) DO_AGY=true; shift ;;
    --all) DO_CLAUDE=true; DO_CODEX=true; DO_AGY=true; shift ;;
    --local) SCOPE="local"; shift ;;
    --global) SCOPE="global"; shift ;;
    --target)
      [[ $# -ge 2 ]] || { echo "Error: --target requires a directory path" >&2; exit 1; }
      SCOPE="local"
      TARGET_ROOT="$2"
      shift 2
      ;;
    --symlink) MODE="symlink"; shift ;;
    --copy) MODE="copy"; shift ;;
    --with-agent) WITH_AGENT=true; shift ;;
    --force) FORCE=true; shift ;;
    --dry-run) DRY_RUN=true; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

if ! $DO_CLAUDE && ! $DO_CODEX && ! $DO_AGY; then
  echo "Error: select at least one target (--claude, --codex, --agy, or --all)." >&2
  echo ""
  usage
  exit 1
fi

if [[ ! -f "${SOURCE_SKILL_DIR}/SKILL.md" ]]; then
  echo "Error: canonical skill not found at ${SOURCE_SKILL_DIR}/SKILL.md" >&2
  exit 1
fi

confirm_overwrite() {
  local dest="$1"
  if [[ ! -e "$dest" && ! -L "$dest" ]]; then
    return 0
  fi
  if $FORCE; then
    return 0
  fi
  if [[ ! -t 0 ]]; then
    echo "Skipped (already exists; re-run with --force): ${dest}" >&2
    return 1
  fi
  read -r -p "Target already exists: ${dest}. Overwrite? [y/N] " reply
  case "$reply" in
    [yY]|[yY][eE][sS]) return 0 ;;
    *) echo "Skipped: ${dest}"; return 1 ;;
  esac
}

install_item() {
  local src="$1"
  local dest="$2"
  local label="$3"
  local is_dir="$4"

  if [[ "$src" == "$dest" ]]; then
    echo "Skipped (source and destination are identical): ${dest}"
    return 0
  fi

  if $DRY_RUN; then
    echo "[dry-run] ${label}: ${MODE} ${src} -> ${dest}"
    return 0
  fi

  if ! confirm_overwrite "$dest"; then
    return 0
  fi

  # A copied install holds the user's own sources. They exist nowhere else, so carry them over.
  local overlay="references/sources.local.md"
  local saved=""
  if [[ "$is_dir" == "true" && ! -L "$dest" && -f "${dest}/${overlay}" ]]; then
    saved="$(cat "${dest}/${overlay}")"
  fi

  mkdir -p "$(dirname "$dest")"
  if [[ -e "$dest" || -L "$dest" ]]; then
    rm -rf "$dest"
  fi

  if [[ "$MODE" == "symlink" ]]; then
    ln -s "$src" "$dest"
    if [[ -n "$saved" && -e "${src}/${overlay}" ]]; then
      # The link points at the clone, which already has local sources of its own.
      printf '%s\n' "$saved" > "${dest}.sources.local.md"
      echo "[note] Kept your earlier local sources in ${dest}.sources.local.md" >&2
    elif [[ -n "$saved" ]]; then
      printf '%s\n' "$saved" > "${src}/${overlay}"
    fi
    echo "[ok] ${label} symlinked -> ${dest}"
  else
    if [[ "$is_dir" == "true" ]]; then
      cp -R "$src" "$dest"
      rm -f "${dest}/${overlay}"
      if [[ -n "$saved" ]]; then
        printf '%s\n' "$saved" > "${dest}/${overlay}"
      fi
    else
      cp "$src" "$dest"
    fi
    echo "[ok] ${label} copied -> ${dest}"
  fi
}

if [[ "$SCOPE" == "global" ]]; then
  CLAUDE_SKILL_DEST="${HOME}/.claude/skills/canon-scout"
  CLAUDE_AGENT_DEST="${HOME}/.claude/agents/canon-scout.md"
  CODEX_SKILL_DEST="${HOME}/.codex/skills/canon-scout"
  AGY_SKILL_DEST="${HOME}/.gemini/config/skills/canon-scout"
else
  CLAUDE_SKILL_DEST="${TARGET_ROOT}/.claude/skills/canon-scout"
  CLAUDE_AGENT_DEST="${TARGET_ROOT}/.claude/agents/canon-scout.md"
  CODEX_SKILL_DEST="${TARGET_ROOT}/.agents/skills/canon-scout"
  AGY_SKILL_DEST="${TARGET_ROOT}/.agent/skills/canon-scout"
fi

echo "Installing canon-scout (scope=${SCOPE}, mode=${MODE})..."

if $DO_CLAUDE; then
  install_item "$SOURCE_SKILL_DIR" "$CLAUDE_SKILL_DEST" "Claude Code skill" "true"
  if $WITH_AGENT; then
    install_item "$SOURCE_AGENT_FILE" "$CLAUDE_AGENT_DEST" "Claude Code sub-agent" "false"
  fi
fi

if $DO_CODEX; then
  install_item "$SOURCE_SKILL_DIR" "$CODEX_SKILL_DEST" "Codex CLI skill" "true"
fi

if $DO_AGY; then
  install_item "$SOURCE_SKILL_DIR" "$AGY_SKILL_DEST" "Antigravity skill" "true"
fi

echo "Done."
