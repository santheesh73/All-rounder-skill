#!/usr/bin/env sh
# Copy the All-rounder skill into a project (or user) skill directory.
#
#   scripts/install.sh <target-project-dir> [host]
#   scripts/install.sh --user claude|agents
#
# host: all       .agents/skills + .claude/skills (default; covers every verified host)
#       agents    .agents/skills: Codex, Gemini CLI, GitHub Copilot, OpenCode, Cursor, Antigravity
#       claude    .claude/skills: Claude Code (OpenCode also reads it)
#       opencode  .opencode/skills: OpenCode native layout
#       agents-md .agents/skills plus a marked pointer block in AGENTS.md, for agents that read
#                 AGENTS.md but have no native skill loader. Safe to rerun.
set -eu
die() { echo "install.sh: $*" >&2; exit 1; }

SRC="$(cd "$(dirname "$0")/.." && pwd)/.agents/skills/all-rounder"
[ -f "$SRC/SKILL.md" ] || { echo "skill source not found at $SRC" >&2; exit 1; }
POINTER=""
ALSO=""

if [ "${1:-}" = "--user" ]; then
  case "${2:-claude}" in
    claude) DEST="$HOME/.claude/skills/all-rounder" ;;
    agents) DEST="$HOME/.agents/skills/all-rounder" ;;
    *) echo "unsupported user host: $2" >&2; exit 2 ;;
  esac
  BASE="$(cd "$HOME" && pwd -P)"; DEST="$BASE/${DEST#"$HOME"/}"
else
  [ $# -ge 1 ] || { sed -n '2,12p' "$0"; exit 2; }
  [ -d "$1" ] || die "target project directory does not exist: $1"
  TARGET="$(cd "$1" && pwd -P)"
  BASE="$TARGET"
  case "${2:-all}" in
    all)       DEST="$TARGET/.agents/skills/all-rounder"; ALSO="$TARGET/.claude/skills/all-rounder" ;;
    agents)    DEST="$TARGET/.agents/skills/all-rounder" ;;
    claude)    DEST="$TARGET/.claude/skills/all-rounder" ;;
    opencode)  DEST="$TARGET/.opencode/skills/all-rounder" ;;
    agents-md) DEST="$TARGET/.agents/skills/all-rounder"; POINTER="$TARGET/AGENTS.md" ;;
    *) echo "unknown host: $2 (use all, agents, claude, opencode, or agents-md)" >&2; exit 2 ;;
  esac
fi


# Safety: never write through a symlink, never delete anything that is not an
# earlier all-rounder install, and never install at the filesystem root.
check_dest() {
  dest=$1 base=$2
  [ "$base" != "/" ] || die "refusing to install at the filesystem root"
  rel=${dest#"$base"/}
  path=$base
  OLDIFS=$IFS; IFS=/; set -f
  for part in $rel; do
    path="$path/$part"
    [ -L "$path" ] && { IFS=$OLDIFS; set +f; die "refusing to write through symlink $path"; }
  done
  IFS=$OLDIFS; set +f
  if [ -e "$dest" ]; then
    [ -d "$dest" ] || die "$dest exists and is not a directory"
    grep -q '^name: all-rounder$' "$dest/SKILL.md" 2>/dev/null \
      || die "$dest exists but is not an all-rounder install; move it aside first"
    for f in $(cd "$dest" && find . -type f ! -name '*.md'); do
      die "$dest contains non-skill file $f; refusing to delete it"
    done
  fi
}

copy_to() {
  check_dest "$1" "$BASE"
  if [ -e "$1" ]; then
    OLD="$(sed -n 's/^  version: "\(.*\)"/\1/p' "$1/SKILL.md" 2>/dev/null || true)"
    echo "Replacing existing all-rounder ${OLD:+v$OLD }at $1"
    rm -rf -- "$1"
  fi
  mkdir -p -- "$(dirname "$1")"
  cp -R -- "$SRC" "$1"
  NEW="$(sed -n 's/^  version: "\(.*\)"/\1/p' "$1/SKILL.md")"
  echo "Installed all-rounder v$NEW -> $1"
}
if [ -n "$POINTER" ] && [ -L "$POINTER" ]; then die "refusing to write through symlink $POINTER"; fi
copy_to "$DEST"
if [ -n "$ALSO" ]; then copy_to "$ALSO"; fi
if command -v python3 >/dev/null 2>&1 && [ -f "$(dirname "$SRC")/../../scripts/fingerprint.py" ]; then
  echo "Content fingerprint: $(python3 "$(dirname "$SRC")/../../scripts/fingerprint.py")"
fi

if [ -n "$POINTER" ]; then
  BEGIN="<!-- all-rounder:begin -->"
  [ ! -L "$POINTER" ] || die "refusing to write through symlink $POINTER"
  if [ -f "$POINTER" ] && grep -q "$BEGIN" "$POINTER"; then
    echo "AGENTS.md pointer already present"
  else
    if [ -s "$POINTER" ]; then printf '\n' >> "$POINTER"; fi
    {
      echo "$BEGIN"
      echo "## Engineering workflow (All-rounder skill)"
      echo ""
      echo "For work that crosses components, changes an API contract, touches authorization, persistent"
      echo "data, migrations, or a release, or that asks for a review, debugging, tests, performance, release"
      echo "readiness, a plan, or a handoff: read \`.agents/skills/all-rounder/SKILL.md\` first and follow it,"
      echo "opening the files it links only when it says to. Skip it for casual chat and trivial edits."
      echo "<!-- all-rounder:end -->"
    } >> "$POINTER"
    echo "Added pointer block to $POINTER"
  fi
fi
