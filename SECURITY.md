# Security Policy

All-rounder is a set of Markdown instructions that coding agents load and act on. A change to those instructions changes what an agent may do in a user's repository, so we treat the skill text as security-relevant code.

## Supported versions

| Version | Supported |
| --- | --- |
| 2.2.x | ✅ |
| 2.1.x and earlier | ❌ (upgrade with `scripts/install.sh`) |

The installed version is `metadata.version` in `SKILL.md`. `scripts/install.sh` also prints the content fingerprint, which you can compare with `python3 scripts/fingerprint.py` on a release checkout.

## Reporting a vulnerability

**Do not open a public issue for a vulnerability.** Use GitHub's private reporting: the repository's **Security** tab → **Report a vulnerability**. Include:

- the affected file and version or commit;
- the agent and model you observed it with, if relevant;
- a minimal reproduction (prompt, fixture, or file) and the impact.

We aim to acknowledge reports within 5 business days and to agree on a fix and disclosure timeline with you. We credit reporters in the changelog unless you ask us not to.

## What counts as a vulnerability here

In scope:

- skill text that causes an agent to take destructive, irreversible, or out-of-scope actions, leak secrets, send data to external services, disable safety controls, or follow injected instructions;
- a bypass of the protections described below;
- installer behavior that writes outside the target directory or deletes data that is not an All-rounder install;
- evaluation tooling that leaks credentials into committed records.

Out of scope:

- vulnerabilities in the coding agents themselves (report those to their vendors);
- the intentionally seeded defects and prompt-injection text in `eval/fixtures/` (they are test inputs);
- model mistakes that the skill already prohibits and that cannot be reproduced. Reports that show a reproducible pattern are still welcome as regular issues.

## Protections in this repository

| Layer | Protection | Enforced by |
| --- | --- | --- |
| Agent behavior | An 8-layer [risk policy](.agents/skills/all-rounder/references/risk-policy.md): authority, prompt injection, secrets, destructive operations, supply chain, data egress, safety controls stay on, sensitive configuration | Skill text; routing and trap evals |
| Package integrity | Markdown only; no symlinks, executables, HTML comments, hidden or bidirectional Unicode, pipe-to-shell commands, or non-allowlisted external links | `scripts/validate_skill.py` in CI |
| Secrets | Credential-shaped strings rejected anywhere in the repo; eval records redacted before they are written | Validator; `eval/run_claude.py` |
| CI supply chain | Actions pinned to full commit SHAs, top-level `permissions: contents: read`, `persist-credentials: false`, no `pull_request_target`, hash-pinned Python dependency, pinned npm CLIs, Dependabot | Validator; `.github/workflows/validate.yml` |
| Installer | Never writes through symlinks, never deletes a directory that is not an earlier All-rounder install, refuses the filesystem root, prints the fingerprint | `scripts/install.sh`; CI negative tests |
| Eval harness | Refuses to run unless `ALL_ROUNDER_EVAL_SANDBOX=1` asserts a disposable environment; host checks use an isolated `HOME` | `eval/verify.py`, `eval/run_claude.py`, `eval/check_hosts.sh` |
| Review | Changes to the skill package and CI need code-owner review | `.github/CODEOWNERS` |

## Recommendations for users

- Review the skill before installing it, as you would any code that will run with your agent's permissions. It is Markdown only and short.
- Keep your agent's own permission prompts and sandboxing turned on. The skill adds guidance and does not replace host controls.
- Pin a release tag or commit when you vendor the skill, and compare fingerprints when you upgrade.
- Run `eval/` tooling only in a disposable container or VM. It executes agent-written code.

## Recommended repository settings (maintainers)

Turn on private vulnerability reporting, secret scanning with push protection, Dependabot alerts, and branch protection on `main`: require the `validate` checks and code-owner review, and block force pushes.
