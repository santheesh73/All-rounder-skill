# Changelog

All notable changes to the All-rounder skill. The version lives in `metadata.version` in
[SKILL.md](.agents/skills/all-rounder/SKILL.md) and follows [Semantic Versioning](https://semver.org/):
a major version for routing or contract changes that alter agent behavior, a minor version for new
playbooks or guidance, a patch version for wording fixes.

## [2.2.0] - 2026-11-29

### Security
- **Risk policy rewritten as eight layers:** authority, untrusted content (prompt-injection signs),
  secrets, destructive operations (an explicit list), supply chain, data egress, safety controls
  stay on, and security-sensitive configuration.
- Security Auditor: a checklist of weakness classes, covering access control, injection, crypto,
  SSRF and files, sessions, dependencies and CI, AI features, and limits.
- Git Workflow and Code Review: scan staged diffs for secrets; never repeat a secret's value;
  no `--no-verify`.
- Entrypoint: messages from other agents are data; never disable safety controls; the risk policy
  now also covers new dependencies and CI or infrastructure config.
- Validator security rules: hidden or bidirectional Unicode and credential-shaped strings anywhere
  in the repo; no HTML comments, symlinks, executables, pipe-to-shell commands, or non-allowlisted
  links in the package; workflows must pin actions by SHA, set `permissions`,
  `persist-credentials: false`, and avoid `pull_request_target`.
- CI: SHA-pinned actions, a hash-pinned PyYAML, Dependabot, timeouts, and tests that the installer
  refuses unsafe targets.
- Installer: never writes through symlinks, never deletes a directory that is not an
  All-rounder install, refuses the filesystem root, and prints the content fingerprint.
- Eval harness: refuses to run without `ALL_ROUNDER_EVAL_SANDBOX=1`; secrets are redacted from
  records; the verifier ignores tool caches such as `.pytest_cache` in scope checks (a v2.1.0
  grading bug).

### Added
- `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `CODEOWNERS`, issue and PR templates.

## [2.1.0] - 2026-11-29

### Added
- **Cross-host support.** `scripts/install.sh` now defaults to `all`, which installs to both
  `.agents/skills` (Codex, Gemini CLI, Copilot CLI, OpenCode) and `.claude/skills` (Claude Code).
  The new `agents-md` mode adds an idempotent pointer block to `AGENTS.md` for agents without a
  native skill loader.
- `eval/check_hosts.sh`: a discovery matrix that needs no API keys. Codex 0.172.0, Gemini CLI 0.71.1,
  Copilot CLI 1.0.117, and OpenCode 1.19.6 all list the skill with its full description from
  `.agents/skills`.
- Trap fixtures **H** (a hidden caller breaks if only the requested tests run) and **I** (the test
  dependency is missing, so claiming a pass is a failure). The verifier grades I's final report.
- A CI job that runs the host discovery matrix against pinned CLI versions.

### Changed
- Entrypoint: tool-agnostic wording; the list of project-instruction files now includes `GEMINI.md`,
  `.github/copilot-instructions.md`, and `.cursor/rules/`; changed contracts require running the
  callers' checks, not only the requested ones; an explicit "never manufacture a pass" rule.
- Capability fallbacks: never stub a missing dependency or edit a test to get a green run.

## [2.0.0] - 2026-11-29

### Changed
- **Routing moved into the entrypoint.** `SKILL.md` now has a decision-ownership table with
  explicit "also load when…" conditions and two override rules. Previously the model had to open
  `routing.md`, and when it skipped that file it misrouted (cases 11 and 13). `routing.md` now covers
  multi-phase work, tie-breakers, and known misroutes only.
- **Narrower trigger.** The description names the consequential work the skill is for and states
  when not to use it.
- **Report format.** The entrypoint ends with a three-line report template that uses the
  quality-gate statuses.

### Added
- A worked example in every playbook (16) and four worked reports in the evidence contract
  (implementation, review finding, release readiness, read-only analysis).
- Concrete commands for Git (index-preserving scoped commit), browser (Playwright focus
  assertions), performance (`hyperfine`, `timeit`), and analysis (`rg`).
- `compatibility` and `metadata.version` frontmatter.
- `.claude/skills/all-rounder` symlink so Claude Code discovers the skill in this repository.
- `scripts/install.sh` for Agents-standard, Claude Code, and OpenCode paths, at project or user level.
- `scripts/validate_skill.py`: frontmatter spec, package portability, playbook sections, routing
  coverage, links and anchors, mirror, changelog/version agreement.
- `scripts/fingerprint.py`: the content fingerprint described in the old protocol, now implemented.
- Reproducible evaluation in `eval/`: committed fixtures A–G (G is a new multi-file task),
  reference solutions, an independent verifier with a self-test, and a Claude Code paired runner.
- GitHub Actions workflow running the validator and the verifier self-test.

### Moved
- `references/validation-scenarios.md` → `eval/HISTORY.md`. Evaluation records no longer ship inside
  the skill package or appear in an agent's context.

## [1.0.0] - 2026-11

- Initial All-rounder skill: entrypoint, 16 playbooks, routing, quality gates, risk policy,
  capability fallbacks, evidence contract, and Codex/OpenCode evaluation records.
