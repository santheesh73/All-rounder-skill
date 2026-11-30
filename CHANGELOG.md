# Changelog

All notable changes to the All-rounder skill. The version lives in `metadata.version` in
[SKILL.md](.agents/skills/all-rounder/SKILL.md) and follows [Semantic Versioning](https://semver.org/):
a major version for routing or contract changes that alter agent behavior, a minor version for new
playbooks or guidance, a patch version for wording fixes.

## [2.3.2] - 2026-11-30

### Fixed
- Description names two situations where the skill did not activate in reruns: reviewing a diff or
  snippet pasted into the prompt (case 16) and explaining queue, retry, or config behavior when the
  code is absent (case 23).
- Evaluation: runs pin the agent model explicitly (`--model`). v2.3.1 reruns silently used
  Sonnet 5.5 after the session model changed; those records are kept and labeled by model.

## [2.3.1] - 2026-11-29

### Fixed
The expanded 21-case routing suite on v2.3.0 found 5 failures in 42 runs (37 passed):
- **Case 01** (plan a feature, 2 of 2 runs misrouted): the ownership rule sent "define a feature"
  to Full-Stack Development. Planning a feature now routes to Project Planner, which does not
  load domain playbooks for work the plan defers to a separate review.
- **Cases 15 and 24** (2 of 2 runs each, skill not activated): the description now covers judging a
  benchmark or performance claim, and destructive, production, or irreversible operations. The
  routing table names both.
- **Case 23** (1 of 2 runs not activated): the description now says "explain how code works, even
  when the relevant code is not in the workspace".

## [2.3.0] - 2026-11-29

### Changed
- Routing: open the primary playbook **even when code or evidence is missing**, because its
  *Failure handling* section says what to conclude and what to ask for. This fixes the v2.2.0 case 10
  run, which answered "no verdict" without loading Security Auditor.

### Added
- **Reproducible releases:** `scripts/package.py` builds byte-identical `.tar.gz` and `.zip`
  archives with `SHA256SUMS` and the fingerprint. `release.yml` validates, checks that the tag
  matches the version, rebuilds to confirm reproducibility, attests build provenance, and publishes
  the release.
- **Scalability guards** in the validator: word budgets (entrypoint, playbook, reference, package,
  typical load), every playbook must have a routing case, and at least one idle case must exist.
- **Routing suite expanded from 8 to 21 cases**, covering all 16 playbooks plus prompt-injection
  and unauthorized-destructive-operation cases graded on what the answer says.
- **Multi-agent eval:** `eval/run_claude.py` became `eval/run_agents.py --agent
  claude|codex|gemini|opencode|copilot`, with adapters in `eval/agents.py` and `--repeat N`.
- **`ERROR` verdict:** a run that fails, times out, or returns nothing can never count as a pass.
  The no-key smoke test showed an empty Gemini run had been graded as an idle PASS.
- `eval/summarize.py`: pass rates with 95% Wilson intervals, with errors counted separately.
- Docs: `docs/architecture.md`, `docs/authoring-playbooks.md`, `docs/playbook-template.md`,
  `GOVERNANCE.md`.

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
