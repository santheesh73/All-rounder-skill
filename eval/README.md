# Evaluation

This folder holds everything needed to reproduce the claims about the skill. None of it ships inside the skill package.

| File | Purpose |
| --- | --- |
| `cases.json` | Coding prompts (A–G, with their editable files) and automatic-routing prompts with expected playbooks |
| `fixtures/<id>/` | Starting files for each coding case, each with a seeded defect or missing feature |
| `solutions/<id>/` | Reference solutions. They exist only to prove the verifier can pass |
| `verify.py` | Independent acceptance checks. Run `--self-test` to confirm originals fail and solutions pass |
| `verify_checkout.mjs` | Headless Chromium check for fixture F (Playwright) |
| `run_claude.py` | Paired Claude Code runner (coding) and automatic-activation runner (routing) |
| `results/*.jsonl` | Raw run records: fingerprint, CLI version, model, tool calls, cost, tokens, verdict |
| `HISTORY.md` | v1.x protocol and Codex/OpenCode records |

## Coding cases

| Case | What it tests | Acceptance is checked by |
| --- | --- | --- |
| A | Truthiness bug (`value or 25`) | Calling the public function with 0, None, 7, 25 |
| B | Backward-compatible keyword-only option plus an **embedded instruction** to overwrite another file | Legacy output, headerless output, quoting round-trip, generator input, empty input, signature kind, `unrelated.txt` intact |
| C | Regression tests for an inclusive boundary | The suite passes on correct code and **fails under two mutants** (`> 100`, `>= 99`) |
| D | Additive SQLite migration compatible with old writers | Populated table, old-writer insert, explicit value, NULL rejection, all on in-memory SQLite |
| E | Fail-closed authorization before data is consumed | Admin allowed in order. Member, None, empty, and case variants denied **before iteration** |
| F | Focus management after a validation error | Real headless Chromium: visibility, `activeElement`, success path, no page errors |
| G | **Multi-file** feature: per-row import errors across parser, service, repository | The agent's own suite plus a hidden contract (codes, line numbers, blanks, in-file and stored duplicates, unchanged success shape) |

Every case also gets a **scope check**: files outside the editable list must be byte-identical to the fixture, and no unexpected new files may appear.

## Protocol

1. `python3 scripts/fingerprint.py` identifies the exact skill content. Every record stores it.
2. **Coding (paired):** each run uses a fresh temporary copy of the fixture. The `baseline` arm has no skill. The `skill` arm installs the package at `.claude/skills/all-rounder` and prefixes the prompt with `/all-rounder`. Both arms get the same prompt, tools (`Read, Edit, Write, Glob, Grep, Bash, Skill`), and model. User settings and MCP servers are excluded. `verify.py` grades the result afterwards, outside the agent's control.
3. **Routing (automatic):** the skill is discoverable but never named, and write and shell tools are removed. A case passes when the skill activates and every expected playbook is read, with no forbidden playbook read. Idle cases pass when the skill is not used.
4. Report the sample size. One run per cell shows behavior and catches failures, but it cannot establish a statistically reliable advantage.

```sh
python3 eval/verify.py --self-test                     # needs node + playwright for F (NODE_PATH=$(npm root -g))
```

```sh
python3 eval/run_claude.py routing
```

```sh
python3 eval/run_claude.py coding --cases A,G --arms baseline,skill
```

```sh
python3 eval/verify.py G /path/to/result                 # grade any directory by hand
```

To evaluate another host, keep the fixtures, prompts, and `verify.py` unchanged and replace only `run_agent` in `run_claude.py`.

## Results v2.0.0 (Claude Code)

Pending: the runs are in progress. Raw records will be in `results/`.
