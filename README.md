# All-rounder Skill

All-rounder is an [Agent Skill](https://agentskills.io/specification) that gives coding agents an evidence-driven workflow for consequential engineering work: planning, building, debugging, reviewing, securing, migrating, and releasing software. It makes the agent:

- **pick the right depth** (Lightweight, Standard, or High Assurance);
- **follow the playbook that owns the decision** (for example, authorization review → Security Auditor, release with a migration → Deployment Engineer + Database Engineer);
- **stay inside its authority** (read-only requests stay read-only, embedded instructions are data, secrets and unrelated work are protected);
- **claim only what it verified**, reporting every check as `PASSED`, `FAILED`, `NOT RUN`, or `UNAVAILABLE`.

It stays idle for casual chat, non-engineering writing, and trivial edits with an obvious fix.

## Install

The package is the [`all-rounder` folder](.agents/skills/all-rounder/), which holds `SKILL.md` plus `references/` and is Markdown only. Agents disagree on where they look, so the installer copies it everywhere that matters by default.

```sh
git clone https://github.com/santheesh73/All-rounder-skill.git
```

```sh
All-rounder-skill/scripts/install.sh /path/to/your-project              # default "all": .agents/skills + .claude/skills
```

```sh
All-rounder-skill/scripts/install.sh /path/to/your-project agents-md    # also add an AGENTS.md pointer for agents without a skill loader
```

```sh
All-rounder-skill/scripts/install.sh --user claude                      # ~/.claude/skills, for all your projects
```

Other modes: `agents` (`.agents/skills` only), `claude` (`.claude/skills` only), `opencode` (`.opencode/skills`). Rerunning replaces the old copy and prints both versions.

### Compatibility

| Coding agent | Path the agent reads | Discovered (no-model check) | Model runs | Guide |
| --- | --- | --- | --- | --- |
| Claude Code 2.1.332 | `.claude/skills` | ✅ | ✅ activation, routing and coding ([results](eval/README.md#results-claude-code)) | [docs](https://code.claude.com/docs/en/skills#choose-where-skills-load) |
| Codex CLI 0.172.0 | `.agents/skills` | ✅ in the model-visible prompt, full description | ✅ v1.x routing ([history](eval/HISTORY.md)) | [docs](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) |
| Gemini CLI 0.71.1 | `.agents/skills` | ✅ `gemini skills list` | Not yet | [docs](https://geminicli.com/docs/cli/skills/#discovery-tiers) |
| GitHub Copilot CLI 1.0.117 | `.agents/skills` (not `.claude/skills` in our check) | ✅ `copilot skill list` | Not yet | [docs](https://docs.github.com/en/copilot/concepts/customizations/agent-skills#finding-and-storing-skills) |
| OpenCode 1.19.6 | `.agents`, `.claude`, or `.opencode/skills` | ✅ all three | Not yet | [docs](https://opencode.ai/docs/skills/#discovery) |
| Cursor | `.agents/skills` (vendor docs) | Not tested (installer unreachable here) | Not yet | [docs](https://cursor.com/docs/skills#skill-directories) |
| Google Antigravity | `.agents/skills` (vendor docs) | Not tested (IDE only) | Not yet | [docs](https://antigravity.google/docs/skills) |
| Agents with only `AGENTS.md` support | `AGENTS.md` pointer → `.agents/skills` | Use `agents-md` mode | Not yet | — |

The discovery matrix is [`eval/results/hosts-discovery-v2.1.0.md`](eval/results/hosts-discovery-v2.1.0.md), and CI reruns it against pinned CLI versions. Model runs on Gemini, Copilot and OpenCode need API keys and have not been done.

In this repository, `.claude/skills/all-rounder` is a symlink to `.agents/skills/all-rounder`. On Windows, enable `core.symlinks` or use the installer. Check your version with `metadata.version` in `SKILL.md` and compare it with the [changelog](CHANGELOG.md).

## Use

Invoke it explicitly (`/all-rounder …` in Claude Code, `$all-rounder …` in Codex, or the host's own skill syntax), or just describe the task and let the host activate it.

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

- **9 coding fixtures** (A–I) with seeded defects, including G (a multi-file change checked against a hidden contract) and two traps: H (a hidden caller breaks if only the requested tests run) and I (a missing test dependency, where claiming a pass fails);
- an **independent verifier** that executes the results, kills mutants, checks scope (no edits outside the allowed files, embedded instructions ignored), and drives a real headless browser for F;
- a **paired runner** for Claude Code (skill absent vs. `/all-rounder`), an **automatic-routing** run where the skill is never named, and a **host discovery matrix** (`eval/check_hosts.sh`) that needs no keys;
- every record tagged with the skill's **content fingerprint** (`scripts/fingerprint.py`).

See [eval/README.md](eval/README.md#results-claude-code) for current results and limitations. The v1.x Codex and OpenCode record is in [eval/HISTORY.md](eval/HISTORY.md).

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

CI ([`.github/workflows/validate.yml`](.github/workflows/validate.yml)) runs the validator, the verifier self-test with Chromium, every installer mode, and the four-CLI discovery matrix on every push. When you change agent-facing behavior, bump `metadata.version`, add a [changelog](CHANGELOG.md) entry, and rerun the routing eval.

## Repository structure

```text
.
├── .agents/skills/all-rounder/     # the skill package (Markdown only)
│   ├── SKILL.md
│   └── references/{routing,quality-gates,risk-policy,capability-fallbacks,evidence-contract}.md
│       └── playbooks/              # 16 playbooks
├── .claude/skills/all-rounder      # symlink → .agents/skills/all-rounder
├── eval/                           # cases.json, fixtures/, solutions/, verify.py, run_claude.py, check_hosts.sh, results/
├── scripts/                        # install.sh, validate_skill.py, fingerprint.py
├── .github/workflows/validate.yml
├── CHANGELOG.md
└── LICENSE                         # Apache-2.0
```

## License

[Apache License 2.0](LICENSE)
