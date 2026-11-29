# Contributing to All-rounder

Thanks for helping improve All-rounder. This project is a portable [Agent Skill](https://agentskills.io/specification), so most contributions are Markdown changes to the instructions that agents follow. We hold those changes to the same bar as code: they must be reviewed, validated, and backed by evidence.

## Ways to contribute

- **Report a misroute or bad behavior.** Open an issue with the *Routing or behavior report* template. Include the prompt, the agent and model, and what the agent read or did.
- **Add a test case.** New fixtures in `eval/fixtures/` with a reference solution and verifier checks are the most valuable contribution.
- **Improve a playbook.** Keep the required sections and the worked example.
- **Verify another agent.** Run `eval/check_hosts.sh`, or run `eval/run_agents.py --agent codex|gemini|opencode|copilot` with your own API key, and share the records.
- **Add a playbook.** Follow [docs/authoring-playbooks.md](docs/authoring-playbooks.md).
- **Report a security issue** privately; see [SECURITY.md](SECURITY.md).

## Development setup

```sh
git clone https://github.com/santheesh73/All-rounder-skill.git && cd All-rounder-skill
```

```sh
python3 -m pip install --require-hashes -r scripts/requirements.txt
```

```sh
python3 scripts/validate_skill.py
```

To run the verifier self-test, use a disposable container or VM. Fixture F also needs Node and Playwright.

```sh
ALL_ROUNDER_EVAL_SANDBOX=1 python3 eval/verify.py --self-test
```

## Rules for changes to the skill package

The package is `.agents/skills/all-rounder/`. `.claude/skills/all-rounder` is a symlink to it.

1. **Markdown only.** No scripts, binaries, symlinks, HTML comments, hidden Unicode, or pipe-to-shell commands. External links only to hosts on the validator allowlist. The validator enforces all of this.
2. **Every playbook keeps the required sections:** Purpose, Activation conditions, Required context, Execution procedure, Decision criteria, Quality and safety rules, Failure handling, Expected result, Completion criteria, Worked example.
3. **Keep the entrypoint short.** `SKILL.md` stays under 500 lines (currently about 100). Put detail in references.
4. **Never weaken the risk policy** without a security review in the PR.
5. **Version and changelog.** For any agent-facing change, bump `metadata.version` (semver: major for routing or contract changes, minor for new guidance, patch for wording) and add a `CHANGELOG.md` entry. CI checks they match.
6. **Evidence for behavior changes.** If you change routing, triggers, or execution rules, run the routing eval (and the coding eval if execution changed), commit the `eval/results/` records, and summarize them in the PR. Records carry the content fingerprint, so they must come from the exact content you are proposing.

## Releasing (maintainers)

1. Make sure `main` is green and `CHANGELOG.md` has a `## [X.Y.Z]` entry matching `metadata.version`.
2. Create a signed tag `vX.Y.Z` on that commit and push it.
3. `release.yml` validates the package, rebuilds the archives twice to prove reproducibility, attests provenance, and publishes the archives, `SHA256SUMS`, and `FINGERPRINT`.

See [GOVERNANCE.md](GOVERNANCE.md) for the versioning and compatibility policy.

## Pull requests

- Use a branch and open a PR against `main`. Fill in the PR template.
- CI must pass: package validation and security rules, the verifier self-test, installer modes and unsafe-target tests, and the host discovery matrix.
- A code owner reviews every change to `.agents/`, `.github/`, `scripts/`, and `eval/`.
- Write commit messages in the imperative mood ("Add retry guidance to Systematic Debugging").

## Code of conduct

By participating you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

By contributing, you agree that your contributions are licensed under the [Apache License 2.0](LICENSE).
