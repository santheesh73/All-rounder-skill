#!/usr/bin/env sh
# Copy the All-rounder skill into a project (or user) skill directory.
#
#   scripts/install.sh <target-project-dir> [host]
#   scripts/install.sh --user claude
#
# host: agents (default: Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, Antigravity)
#       claude (Claude Code: .claude/skills)
#       opencode (OpenCode native: .opencode/skills)
set -eu

SRC="$(cd "$(dirname "$0")/.." && pwd)/.agents/skills/all-rounder"
[ -f "$SRC/SKILL.md" ] || { echo "skill source not found at $SRC" >&2; exit 1; }

if [ "${1:-}" = "--user" ]; then
  case "${2:-claude}" in
    claude) DEST="$HOME/.claude/skills/all-rounder" ;;
    agents) DEST="$HOME/.agents/skills/all-rounder" ;;
    *) echo "unsupported user host: $2" >&2; exit 2 ;;
  esac
else
  [ $# -ge 1 ] || { sed -n '2,10p' "$0"; exit 2; }
  TARGET="$(cd "$1" && pwd)"
  case "${2:-agents}" in
    agents)   DEST="$TARGET/.agents/skills/all-rounder" ;;
    claude)   DEST="$TARGET/.claude/skills/all-rounder" ;;
    opencode) DEST="$TARGET/.opencode/skills/all-rounder" ;;
    *) echo "unknown host: $2 (use agents, claude, or opencode)" >&2; exit 2 ;;
  esac
fi

if [ -e "$DEST" ]; then
  OLD="$(sed -n 's/^  version: "\(.*\)"/\1/p' "$DEST/SKILL.md" 2>/dev/null || true)"
  echo "Replacing existing all-rounder ${OLD:+v$OLD }at $DEST"
  rm -rf "$DEST"
fi
mkdir -p "$(dirname "$DEST")"
cp -R "$SRC" "$DEST"
NEW="$(sed -n 's/^  version: "\(.*\)"/\1/p' "$DEST/SKILL.md")"
echo "Installed all-rounder v$NEW -> $DEST"
