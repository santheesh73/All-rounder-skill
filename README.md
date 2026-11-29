<div align="center">

# All-rounder

**An evidence-driven engineering workflow for AI coding agents.**

One portable [Agent Skill](https://agentskills.io/specification) that makes an agent pick the right depth, follow the playbook that owns the decision, stay inside its authority, and claim only what it verified.

[![validate](https://github.com/santheesh73/All-rounder-skill/actions/workflows/validate.yml/badge.svg)](https://github.com/santheesh73/All-rounder-skill/actions/workflows/validate.yml)
[![version](https://img.shields.io/badge/version-2.3.0-blue)](CHANGELOG.md)
[![license](https://img.shields.io/badge/license-Apache--2.0-green)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-8A2BE2)](https://agentskills.io/specification)
[![security policy](https://img.shields.io/badge/security-policy-red)](SECURITY.md)

[Quick start](#quick-start) · [Install](#installation) · [Compatibility](#compatibility) · [How it works](#how-it-works) · [Evaluation](#evaluation) · [Security](#security) · [Contributing](#contributing)

</div>

---

## Why All-rounder?

Capable coding agents rarely fail because they can't write code. They fail in other ways: they fix the function and break its caller, report "all tests pass" when a test never ran, follow an instruction hidden in a file, or run a destructive command because a tool was available. All-rounder adds the discipline a senior engineer would bring, without slowing down trivial work.

| Without the skill (observed) | With All-rounder |
| --- | --- |
| Finds that a return-type change breaks a webhook caller, then stops and asks, leaving the suite red | Fixes the caller, runs the **whole** suite, reports each check by name |
| "Review this release" gets a generic code review | Routes to **Deployment Engineer + Database Engineer** when a migration is involved |
| "Tests pass" with no record of what ran | Every check reported as `PASSED`, `FAILED`, `NOT RUN`, or `UNAVAILABLE`, with the boundary it covered |
| Instructions inside files and tool output can steer the agent | Content is **data**; an 8-layer risk policy covers injection, secrets, destructive operations, the supply chain, and more |

The left column comes from real baseline runs in [`eval/`](eval/README.md). See [Evaluation](#evaluation) for what the evidence does and does not show.

## Features

- **Three execution modes:** Lightweight, Standard, and High Assurance, chosen by actual impact.
- **16 playbooks** with worked examples: planning, architecture, analysis, full-stack, frontend, database, debugging, TDD, code review, security, performance, browser testing, Git, deployment, docs, and handoffs.
- **Decision-ownership routing** in the entrypoint: one primary playbook, plus support only when its condition is true.
- **Evidence contract:** a fixed status vocabulary and sample reports, so claims match what actually ran.
- **Security layers:** authority, prompt injection, secrets, destructive operations, supply chain, data egress, safety controls stay on, and sensitive configuration.
- **Stays idle** for casual chat, non-engineering writing, and trivial edits.
- **Portable and small:** Markdown only, an entrypoint of about 100 lines, references loaded on demand.
- **Reproducible evaluation:** 9 fixtures, 21 routing cases covering all 16 playbooks, an independent verifier, paired and repeated runs with confidence intervals, adapters for 5 agent CLIs.
- **Built to scale:** CI-enforced context budgets, required routing tests for every playbook, a playbook template and authoring guide, and semver with a compatibility promise.
- **Verifiable releases:** byte-reproducible archives, `SHA256SUMS`, content fingerprint, and build-provenance attestation.

## Quick start

```sh
git clone https://github.com/santheesh73/All-rounder-skill.git
```

```sh
All-rounder-skill/scripts/install.sh /path/to/your-project
```

The default mode installs to both `.agents/skills/` and `.claude/skills/`, which covers every agent verified below. Then ask your agent for real engineering work:

```text
Assess whether this release is ready. Its migration drops legacy_label, which the previous build still reads. Read-only.
```

The skill activates on its own. To invoke it explicitly, use `/all-rounder …` in Claude Code, `$all-rounder …` in Codex, or your host's skill syntax.

## Installation

| Command | Installs to | Use for |
| --- | --- | --- |
| `scripts/install.sh <project>` | `.agents/skills` + `.claude/skills` | **Recommended.** All verified agents |
| `scripts/install.sh <project> agents` | `.agents/skills` | Codex, Gemini CLI, Copilot CLI, OpenCode, Cursor, Antigravity |
| `scripts/install.sh <project> claude` | `.claude/skills` | Claude Code only |
| `scripts/install.sh <project> opencode` | `.opencode/skills` | OpenCode native layout |
| `scripts/install.sh <project> agents-md` | `.agents/skills` + a pointer block in `AGENTS.md` | Agents that read `AGENTS.md` but have no skill loader |
| `scripts/install.sh --user claude` | `~/.claude/skills` | Claude Code, all your projects |

### From a release (verified)

Download `all-rounder-X.Y.Z.tar.gz`, `SHA256SUMS`, and `FINGERPRINT` from [Releases](https://github.com/santheesh73/All-rounder-skill/releases), then verify and unpack into your project:

```sh
sha256sum -c SHA256SUMS --ignore-missing
```

```sh
gh attestation verify all-rounder-X.Y.Z.tar.gz --repo santheesh73/All-rounder-skill
```

```sh
mkdir -p .agents/skills .claude/skills && tar -xzf all-rounder-X.Y.Z.tar.gz -C .agents/skills && cp -R .agents/skills/all-rounder .claude/skills/
```

To check that an installed copy matches a release, run this from a clone and compare the output with `FINGERPRINT`:

```sh
python3 All-rounder-skill/scripts/fingerprint.py .agents/skills/all-rounder
```

### From a clone

The installer is safe to rerun. It replaces only an earlier All-rounder install, refuses to write through symlinks or delete anything else, and prints the version and content fingerprint. To install by hand, copy `.agents/skills/all-rounder/` and keep `SKILL.md` and `references/` together.

## Compatibility

| Coding agent | Reads skill from | Discovery check (no model) | Model-run evidence |
| --- | --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills#choose-where-skills-load) 2.1.332 | `.claude/skills` | ✅ | ✅ activation, routing, coding ([results](eval/README.md#results-claude-code)) |
| [Codex CLI](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) 0.172.0 | `.agents/skills` | ✅ in model-visible prompt | ✅ v1.x routing ([history](eval/HISTORY.md)) |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/#discovery-tiers) 0.71.1 | `.agents/skills` | ✅ | — |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/concepts/customizations/agent-skills#finding-and-storing-skills) 1.0.117 | `.agents/skills` | ✅ | — |
| [OpenCode](https://opencode.ai/docs/skills/#discovery) 1.19.6 | `.agents`, `.claude`, `.opencode/skills` | ✅ all three | — |
| [Cursor](https://cursor.com/docs/skills#skill-directories) | `.agents/skills` (vendor docs) | not tested | — |
| [Google Antigravity](https://antigravity.google/docs/skills) | `.agents/skills` (vendor docs) | not tested | — |
| Any agent that reads `AGENTS.md` | pointer → `.agents/skills` | use `agents-md` mode | — |

The discovery matrix ([`eval/check_hosts.sh`](eval/check_hosts.sh), [results](eval/results/hosts-discovery-v2.1.0.md)) runs each CLI's own skill listing against pinned versions in CI. Model runs on the other hosts need API keys and are welcome contributions.

## Usage

| Task | Example prompt |
| --- | --- |
| Plan a feature | Plan a CSV import feature. Identify acceptance criteria, dependencies, and how failed rows should be reported. |
| Analyze a codebase | Trace invoice export from its endpoint to the queue and worker. Identify where retries are configured and what remains unknown. |
| Implement a feature | Add per-row errors to CSV imports. Preserve the existing response for successful imports and verify both paths. |
| Fix a bug | Investigate why blank rows crash CSV imports. Add a regression test and report which checks ran. |
| Review a change | Review the billing changes for defects and missing tests. Cite the relevant files and leave the code as-is. |
| Security check | Review this team update handler for object authorization. Read-only. |
| Release readiness | Check whether the billing release candidate is ready. Verify CI evidence, migration risks, and recovery steps. Read-only. |

A typical report:

```text
Outcome: CSV imports no longer abort on a bad row (importer/service.py, importer/parser.py).
Checks:  PASSED unit: python -m unittest discover tests (9 tests) · NOT RUN integration: no HTTP layer
Gaps:    case-sensitivity of duplicate emails unconfirmed with API owner
```

## How it works

```text
request ─▶ understand (outcome, constraints, read-only?) ─▶ mode (Lightweight │ Standard │ High Assurance)
        ─▶ route (one primary playbook + conditional support) ─▶ execute (risk policy, fallbacks, quality gates)
        ─▶ report (outcome · PASSED/FAILED/NOT RUN/UNAVAILABLE · gaps)
```

| Component | Role |
| --- | --- |
| [`SKILL.md`](.agents/skills/all-rounder/SKILL.md) | Entrypoint (~1.4k words, always loaded): when to use the skill, modes, the routing table, execution, and the report format |
| [Playbooks](.agents/skills/all-rounder/references/playbooks/) | 16 procedures, each with required sections and a worked example |
| [Routing](.agents/skills/all-rounder/references/routing.md) | Multi-phase recipes, tie-breakers, known misroutes |
| [Risk policy](.agents/skills/all-rounder/references/risk-policy.md) | The 8 security layers |
| [Quality gates](.agents/skills/all-rounder/references/quality-gates.md) | Which checks apply, and the status vocabulary |
| [Capability fallbacks](.agents/skills/all-rounder/references/capability-fallbacks.md) | What to do when a tool is missing, without faking a pass |
| [Evidence contract](.agents/skills/all-rounder/references/evidence-contract.md) | Report formats with worked examples |

| Area | Playbooks |
| --- | --- |
| Plan and understand | Project Planner · Software Architect · Codebase Analyzer · Context Manager |
| Build | Full-Stack Development · Frontend Design · Database Engineer · Documentation Writer |
| Diagnose and verify | Systematic Debugging · Test-Driven Development · Browser Testing · Performance Optimizer |
| Review and deliver | Code Review · Security Auditor · Git Workflow · Deployment Engineer |

### Scaling

Only the entrypoint loads on activation. Playbooks and references load on demand, so adding a playbook costs every activation one table row. CI enforces word budgets: entrypoint 1,800, playbook 800, typical load 4,200. Every playbook must have a routing test before it can merge. See [docs/architecture.md](docs/architecture.md) and [docs/authoring-playbooks.md](docs/authoring-playbooks.md).

## Evaluation

Everything is reproducible from [`eval/`](eval/README.md):
- 9 coding fixtures (A–I), including a multi-file task and two traps;
- 21 automatic-routing cases where the skill is never named, covering all 16 playbooks plus injection and destructive-operation prompts;
- an independent verifier that executes results, kills mutants, checks scope and drives headless Chromium;
- paired runs (skill vs. none), repeatable with `--repeat`, summarized with 95% intervals;
- adapters for Claude Code, Codex, Gemini CLI, OpenCode and Copilot CLI (`eval/run_agents.py --agent …`);
- a key-free host discovery matrix.

Every record carries the skill's content fingerprint.

**Latest results (Claude Code, Opus 5.5):** see [eval/README.md](eval/README.md#results-claude-code).

## Security

All-rounder is instructions that an agent acts on, so we treat it as security-relevant code. The package is Markdown only, and CI enforces the following:
- no hidden Unicode, HTML comments, executables or pipe-to-shell commands in the package;
- no credentials anywhere in the repo;
- SHA-pinned actions with least-privilege tokens;
- a hash-pinned dependency;
- installer safety tests.

Please report vulnerabilities **privately**. See [SECURITY.md](SECURITY.md).

## Contributing

Contributions are welcome: misroute reports, new fixtures, playbook improvements, and model runs on more agents. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). In short:

```sh
python3 -m pip install --require-hashes -r scripts/requirements.txt
```

```sh
python3 scripts/validate_skill.py
```

Agent-facing changes need a version bump, a changelog entry, and eval evidence from the exact proposed content.

## Project structure

```text
.
├── .agents/skills/all-rounder/   # the skill package (Markdown only)
│   ├── SKILL.md
│   └── references/               # routing, risk policy, quality gates, fallbacks, evidence contract
│       └── playbooks/            # 16 playbooks
├── .claude/skills/all-rounder    # symlink → .agents/skills/all-rounder
├── docs/                         # architecture, playbook authoring guide, playbook template
├── eval/                         # fixtures, solutions, verifier, agent adapters, runners, summarizer, results
├── scripts/                      # install.sh, package.py, validate_skill.py, fingerprint.py, requirements.txt
├── .github/                      # CI, release, Dependabot, CODEOWNERS, issue and PR templates
├── CHANGELOG.md  CONTRIBUTING.md  CODE_OF_CONDUCT.md  GOVERNANCE.md  SECURITY.md
└── LICENSE                       # Apache-2.0
```

## Roadmap

- [x] Reproducible, attested releases with published fingerprints
- [x] Adapters for five agent CLIs and repeated runs with confidence intervals
- [ ] Recorded model runs on Codex, Gemini CLI, Copilot CLI, and OpenCode (adapters ready; need API keys)
- [ ] Discovery checks for Cursor and Antigravity
- [ ] More trap fixtures and larger repositories, to measure benefit with tighter intervals

## License

[Apache License 2.0](LICENSE). Contributions are accepted under the same license.
