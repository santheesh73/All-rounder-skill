# Changelog

All notable changes to the All-rounder skill. The version lives in `metadata.version` in
[SKILL.md](.agents/skills/all-rounder/SKILL.md) and follows [Semantic Versioning](https://semver.org/):
a major version for routing or contract changes that alter agent behavior, a minor version for new
playbooks or guidance, a patch version for wording fixes.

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
