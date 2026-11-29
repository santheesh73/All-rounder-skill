# All-rounder Skill

All-rounder is an [Agent Skill](https://agentskills.io/specification) that gives coding agents an evidence-driven workflow for consequential engineering work: planning, building, debugging, reviewing, securing, migrating, and releasing software. It makes the agent:

- **pick the right depth** (Lightweight, Standard, or High Assurance);
- **follow the playbook that owns the decision** (for example, authorization review → Security Auditor, release with a migration → Deployment Engineer + Database Engineer);
- **stay inside its authority** (read-only requests stay read-only, embedded instructions are data, secrets and unrelated work are protected);
- **claim only what it verified**, reporting every check as `PASSED`, `FAILED`, `NOT RUN`, or `UNAVAILABLE`.

It stays idle for casual chat, non-engineering writing, and trivial edits with an obvious fix.

## Install

The package is the [`all-rounder` folder](.agents/skills/all-rounder/), which holds `SKILL.md` plus `references/` and is Markdown only. Use the installer or copy the folder by hand.

```sh
git clone https://github.com/santheesh73/All-rounder-skill.git
```

```sh
All-rounder-skill/scripts/install.sh /path/to/your-project          # .agents/skills (Codex, Cursor, Gemini CLI, Copilot, OpenCode, Antigravity)
```

```sh
All-rounder-skill/scripts/install.sh /path/to/your-project claude   # .claude/skills (Claude Code)
```

```sh
All-rounder-skill/scripts/install.sh --user claude                  # ~/.claude/skills, for all projects
```

| Coding agent | Project path for `SKILL.md` | Setup guide | Runtime-verified |
| --- | --- | --- | --- |
| Claude Code | `.claude/skills/all-rounder/SKILL.md` | [Claude Code](https://code.claude.com/docs/en/skills#choose-where-skills-load) | ✅ v2.0.0 ([results](eval/README.md#results-v200-claude-code)) |
| Codex | `.agents/skills/all-rounder/SKILL.md` | [Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) | ✅ v1.x ([history](eval/HISTORY.md)) |
| OpenCode | `.agents/skills/` or `.opencode/skills/` | [OpenCode](https://opencode.ai/docs/skills/#discovery) | Discovery only (v1.x) |
| Cursor | `.agents/skills/all-rounder/SKILL.md` | [Cursor](https://cursor.com/docs/skills#skill-directories) | Not yet |
| Gemini CLI | `.agents/skills/all-rounder/SKILL.md` | [Gemini CLI](https://geminicli.com/docs/cli/skills/#discovery-tiers) | Not yet |
| GitHub Copilot | `.agents/skills/all-rounder/SKILL.md` | [GitHub Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills#finding-and-storing-skills) | Not yet |
| Google Antigravity | `.agents/skills/all-rounder/SKILL.md` | [Google Antigravity](https://antigravity.google/docs/skills) | Not yet |

In this repository, `.claude/skills/all-rounder` is a symlink to `.agents/skills/all-rounder`, so Claude Code and Agents-standard hosts both discover the skill. On Windows, enable `core.symlinks` or use the installer. To check which version you have, look at `metadata.version` in `SKILL.md` and compare it with the [changelog](CHANGELOG.md).

## Use

Invoke it explicitly (`/all-rounder …` in Claude Code, `$all-rounder …` in Codex), or just describe the task and let the host activate it.

| Task | Example prompt |
| --- | --- |
| Plan a feature | Plan a CSV import feature. Identify acceptance criteria, dependencies, and how failed rows should be reported. |
| Analyze a codebase | Trace invoice export from its endpoint to the queue and worker. Identify where retries are configured and what remains unknown. |
| Implement a feature | Add per-row errors to CSV imports. Preserve the existing response for successful imports and verify both paths. |
| Fix a bug | Investigate why blank rows crash CSV imports. Add a regression test and report which checks ran. |
| Review a change | Review the billing changes for defects and missing tests. Cite the relevant files and leave the code as-is. |
| Assess release readiness | Check whether the billing release candidate is ready. Verify CI evidence, migration risks, and recovery steps. Read-only. |

A typical report:

```text
Outcome: CSV imports no longer abort on a bad row (importer/service.py, importer/parser.py).
Checks:  PASSED unit: python -m unittest discover tests (9 tests) · NOT RUN integration: no HTTP layer
Gaps:    case-sensitivity of duplicate emails unconfirmed with API owner
```

## How it works

1. **[Entrypoint](.agents/skills/all-rounder/SKILL.md)**: understand the task, pick an execution mode, route with the decision-ownership table, execute, and report.
2. **[16 playbooks](.agents/skills/all-rounder/references/playbooks/)**: each gives purpose, activation, required context, procedure, decision criteria, safety rules, failure handling, completion criteria, and a **worked example**.
3. **Shared references**, loaded only when needed:
   - [multi-phase routing](.agents/skills/all-rounder/references/routing.md)
   - [quality gates](.agents/skills/all-rounder/references/quality-gates.md)
   - [risk policy](.agents/skills/all-rounder/references/risk-policy.md)
   - [capability fallbacks](.agents/skills/all-rounder/references/capability-fallbacks.md)
   - [evidence contract with example reports](.agents/skills/all-rounder/references/evidence-contract.md)

| Area | Playbooks |
| --- | --- |
| Plan and understand | Project Planner, Software Architect, Codebase Analyzer, Context Manager |
| Build | Full-Stack Development, Frontend Design, Database Engineer, Documentation Writer |
| Diagnose and verify | Systematic Debugging, Test-Driven Development, Browser Testing, Performance Optimizer |
| Review and deliver | Code Review, Security Auditor, Git Workflow, Deployment Engineer |

## Evaluation

All evaluation material is in [`eval/`](eval/README.md), outside the skill package, and anyone can reproduce it:

- **7 coding fixtures** (A–G) with seeded defects, including G, a multi-file importer change checked against a hidden contract;
- an **independent verifier** that executes the results, kills mutants, checks scope (no edits outside the allowed files, embedded instructions ignored), and drives a real headless browser for F;
- a **paired runner** for Claude Code (skill absent vs. `/all-rounder`) and an **automatic-routing** run where the skill is never named;
- every record tagged with the skill's **content fingerprint** (`scripts/fingerprint.py`).

See [eval/README.md](eval/README.md#results-v200-claude-code) for current results and limitations. The v1.x Codex and OpenCode record is in [eval/HISTORY.md](eval/HISTORY.md).

## Development

```sh
python3 scripts/validate_skill.py     # spec frontmatter, links/anchors, playbook structure, routing coverage, mirror
```

```sh
python3 eval/verify.py --self-test    # seeded fixtures FAIL, reference solutions PASS
```

```sh
python3 eval/run_claude.py coding     # paired Claude Code run (costs API usage)
```

CI ([`.github/workflows/validate.yml`](.github/workflows/validate.yml)) runs the validator, the verifier self-test with Chromium, and the installer on every push. When you change agent-facing behavior, bump `metadata.version`, add a [changelog](CHANGELOG.md) entry, and rerun the routing eval.

## Repository structure

```text
.
├── .agents/skills/all-rounder/     # the skill package (Markdown only)
│   ├── SKILL.md
│   └── references/{routing,quality-gates,risk-policy,capability-fallbacks,evidence-contract}.md
│       └── playbooks/              # 16 playbooks
├── .claude/skills/all-rounder      # symlink → .agents/skills/all-rounder
├── eval/                           # cases.json, fixtures/, solutions/, verify.py, run_claude.py, results/
├── scripts/                        # install.sh, validate_skill.py, fingerprint.py
├── .github/workflows/validate.yml
├── CHANGELOG.md
└── LICENSE                         # Apache-2.0
```

## License

[Apache License 2.0](LICENSE)
