# Architecture

All-rounder is built to stay **small at load time and safe to grow**. This page explains the design so contributors can extend it without hurting either property.

## Layers

```text
┌──────────────────────────────────────────────────────────────────────────┐
│ Host agent (Claude Code, Codex, Gemini CLI, Copilot CLI, OpenCode, …)     │
│   reads frontmatter `description` → decides to activate                  │
└───────────────┬──────────────────────────────────────────────────────────┘
                ▼  always loaded on activation (~1.4k words, budget 1.8k)
┌──────────────────────────────────────────────────────────────────────────┐
│ SKILL.md: understand → mode → route (ownership table) → execute → report │
└───────┬───────────────────────────────┬──────────────────────────────────┘
        ▼ one primary + conditional      ▼ only when the step needs it
┌───────────────────────────┐   ┌──────────────────────────────────────────┐
│ playbooks/*.md (16)       │   │ risk-policy · quality-gates · fallbacks  │
│ ≤800 words each           │   │ evidence-contract · routing (multi-phase)│
└───────────────────────────┘   └──────────────────────────────────────────┘
```

**Progressive disclosure is the scaling strategy.** Adding a playbook adds one table row (about 30 words) to what every activation loads. The playbook body is loaded only when its row matches. The validator enforces a *typical load* budget: entrypoint, two largest playbooks, risk policy and quality gates, under 4,200 words. Context cost stays bounded as the catalog grows.

## Design rules

| Rule | Why | Enforced by |
| --- | --- | --- |
| Route by **decision owner**, not keywords | Surface words such as "review" mislead. The owner of the property under review leads | Ownership rules in `SKILL.md`; routing eval |
| One primary playbook, support only when its condition is true | Prevents reading everything "just in case", which costs tokens and dilutes instructions | Routing eval checks for missing and extra playbooks |
| Fixed playbook sections, including a worked example | Agents follow examples better than abstractions, and the structure makes review easy | Validator |
| Shared policy lives in references, not in each playbook | One place to strengthen security and evidence rules | Validator link checks |
| Markdown only, host-neutral wording | Works in any Agent Skills host, with nothing executable to audit | Validator security rules |
| Status vocabulary `PASSED / FAILED / NOT RUN / UNAVAILABLE` | Makes overclaiming visible | Evidence contract; trap fixture I |

## Evidence pipeline

```text
cases.json ──▶ run_agents.py --agent X ──▶ disposable workdir + skill at X's path
                                             │  agent runs headless
                                             ▼
                verify.py (executes results, scope check, report grading)
                                             ▼
               results/*.jsonl  (fingerprint, agent, model, trace, verdict; secrets redacted)
                                             ▼
               summarize.py ──▶ pass rate with 95% CI, errors counted separately
```

Every record carries the **content fingerprint** of the skill it tested, so a result can never be attributed to content it didn't run against. Runs that didn't complete are `ERROR` and are excluded from pass rates.

## Release pipeline

Tag `vX.Y.Z`, then `release.yml` runs these steps:
1. validate the package;
2. check that the tag matches `metadata.version`;
3. build the archives (`scripts/package.py`);
4. rebuild and compare the checksums to prove reproducibility;
5. attest build provenance;
6. publish the release with `SHA256SUMS` and `FINGERPRINT`.

Users can verify an archive with `sha256sum -c` or `gh attestation verify`.
