# Host discovery, skill v2.1.0 (2026-11-29)

Produced by `bash eval/check_hosts.sh <bin-dir>`. No model and no API keys: each CLI ran its own skill listing in a fresh git project with an isolated `HOME`. "found" means the CLI listed `all-rounder` with the full description.

| Host | Version | .agents/skills | .claude/skills | .opencode/skills |
| --- | --- | --- | --- | --- |
| codex | codex-cli 0.172.0 | found | not found | not found |
| gemini | 0.71.1 | found | not found | not found |
| copilot | GitHub Copilot CLI 1.0.117. | found | not found | not found |
| opencode | 1.19.6 | found | found | found |

For Codex, the probe was `codex debug prompt-input`, which renders the model-visible prompt. The skill appears in its skills list with the full 756-character description.

Claude Code (2.1.332) uses `.claude/skills`. It was verified separately with real model runs; see `claude-routing-v2.0.0.jsonl` and `claude-coding-*.jsonl`.

Copilot's `skill --help` lists `.claude/skills/` as a project source, but this probe did not find the skill there. Use `.agents/skills` for Copilot.

Not tested: Cursor (the installer host was unreachable from the test network) and Google Antigravity (IDE only).
