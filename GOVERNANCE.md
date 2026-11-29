# Governance

## Roles

- **Maintainers** (listed in [CODEOWNERS](.github/CODEOWNERS)) review and merge changes, cut releases, and handle security reports.
- **Contributors** propose changes through pull requests and issues. Contributors with a sustained record of high-quality, evidence-backed contributions may be invited to become maintainers.

## Decisions

- **Day-to-day changes** (docs, fixtures, wording) need one maintainer approval and green CI.
- **Agent-facing behavior changes** (routing, triggers, execution rules, the risk policy) need maintainer approval, eval evidence from the exact proposed content, a version bump, and a changelog entry. Changes that weaken the risk policy also need an explicit security review in the PR.
- **Disagreements** are settled by evidence first (eval results, reproducible cases), then by maintainer consensus. The lead maintainer decides if consensus is not reached.

## Releases

Releases follow [Semantic Versioning](https://semver.org/):
- **major** for routing or contract changes that alter agent behavior;
- **minor** for new playbooks or guidance;
- **patch** for wording fixes.

A release is a signed tag `vX.Y.Z` matching `metadata.version`. CI builds reproducible archives, attests their provenance, and publishes checksums and the content fingerprint.

## Compatibility promise

Within a major version:
- the install paths, playbook names, status vocabulary, and the report format in the evidence contract stay stable;
- playbooks are not removed (they may be merged, with a routing redirect, in a minor release);
- the entrypoint and typical-load word budgets do not grow by more than 25% without a major release.
