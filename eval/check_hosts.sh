#!/usr/bin/env bash
# Discovery check across coding-agent CLIs, using no model and no API keys.
# For each host and each install layout, checks whether the host finds and parses
# the skill (name + full description) in a fresh git project with an isolated HOME.
#
#   eval/check_hosts.sh [bin-dir]   # bin-dir holds gemini/opencode/copilot/codex (default: npx cache)
#
# Install pinned CLIs first, for example:
#   npm install --prefix /tmp/hosts @google/gemini-cli@0.71.1 opencode-ai@1.19.6 \
#       @github/copilot@1.0.117 @openai/codex@0.172.0
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BIN="${1:-}"
tool() { if [ -n "$BIN" ]; then echo "$BIN/$1"; else command -v "$1"; fi; }
# The last words of the current description: present only if the host kept the whole text.
DESC_TAIL="$(python3 - "$ROOT/.agents/skills/all-rounder/SKILL.md" <<'PY'
import re, sys, yaml
text = open(sys.argv[1], encoding="utf-8").read()
desc = yaml.safe_load(re.match(r"^---\n(.*?)\n---\n", text, re.S).group(1))["description"]
print(" ".join(desc.split()[-4:]))
PY
)"

probe() { # host dir -> prints the host's view of skills
  local host=$1 dir=$2
  case $host in
    gemini)   (cd "$dir" && HOME="$dir" timeout 90 "$(tool gemini)" skills list 2>&1) ;;
    opencode) (cd "$dir" && HOME="$dir" timeout 90 "$(tool opencode)" debug skill 2>&1) ;;
    copilot)  (cd "$dir" && HOME="$dir" timeout 90 "$(tool copilot)" skill list 2>&1) ;;
    codex)    (cd "$dir" && HOME="$dir" timeout 90 "$(tool codex)" debug prompt-input "hi" 2>&1) ;;
  esac
}

version() {
  case $1 in
    codex) "$(tool codex)" --version 2>/dev/null | tail -1 ;;
    copilot) "$(tool copilot)" --version 2>/dev/null | head -1 ;;
    *) "$(tool "$1")" --version 2>/dev/null | tail -1 ;;
  esac
}

echo "| Host | Version | .agents/skills | .claude/skills | .opencode/skills |"
echo "| --- | --- | --- | --- | --- |"
for host in codex gemini copilot opencode; do
  if ! tool "$host" >/dev/null 2>&1 || [ ! -x "$(tool "$host")" ]; then
    echo "| $host | not installed | — | — | — |"; continue
  fi
  row="| $host | $(version "$host") |"
  for layout in agents claude opencode; do
    dir="$(mktemp -d)"; (cd "$dir" && git init -q)
    sh "$ROOT/scripts/install.sh" "$dir" "$layout" >/dev/null
    out="$(probe "$host" "$dir")"
    if grep -q "all-rounder" <<<"$out" && grep -q "$DESC_TAIL" <<<"$out"; then row+=" found |"
    elif grep -q "all-rounder" <<<"$out"; then row+=" found, description truncated |"
    else row+=" not found |"; fi
    rm -rf "$dir"
  done
  echo "$row"
done
