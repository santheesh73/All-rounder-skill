# Multi-phase routing

The routing table in [SKILL.md](../SKILL.md#3-route-to-the-playbook-that-owns-the-decision) picks the primary playbook for one decision. This reference covers work that moves through several decisions. Each phase has one primary playbook. Switch primaries when the decision changes, and carry forward findings that still match the current files and revision.

## Phase recipes

| Situation | Phase order | Notes |
| --- | --- | --- |
| New application or large feature | Project Planner → Software Architect (only for costly choices) → Full-Stack Development per slice → Deployment Engineer if release is in scope | Verify each slice before starting the next. Add Security and Database support per slice, not globally. |
| Single-file edit with a known cause | Lightweight, no playbook | Inspect the path, make the change, run one focused check. Escalate only if the check surprises you. |
| Bug with an unclear cause | Systematic Debugging → TDD for the regression test → the domain playbook if the fix changes a contract | Do not patch before a hypothesis is supported. |
| Visual redesign | Frontend Design → Browser Testing | If no browser is available, report rendered checks as `UNAVAILABLE`. Add Performance only for a stated budget or measured problem. |
| Slow query | Database Engineer → Performance Optimizer | Database owns result and visibility preservation. Performance owns the before-and-after measurement. |
| Release assessment | Deployment Engineer (+ Database Engineer for any migration or persistent-data change) | Reuse review and test evidence only if it belongs to the exact candidate revision. |
| Security fix | Security Auditor → TDD for allow and deny regression tests → Code Review of the final diff if requested | Verify at the real enforcement boundary. |
| Unfamiliar codebase, then change | Codebase Analyzer → the owning playbook | Stop analysis once the entry point, wiring, and affected callers are known. |
| Interrupted work | Context Manager → the next owning playbook if resumption is requested | Re-verify anything recorded against an older revision. |

## Tie-breakers

1. **Decision over vocabulary.** "Review" does not mean Code Review. Route to the owner of the property under review (authorization, migration safety, test evidence, performance).
2. **Explicit support beats general caution.** Load a support playbook only when its condition in the routing table is true. A reflexive "might be relevant" is not a condition.
3. **Specialists first.** If an installed specialist skill covers the phase, follow it and use All-rounder only for an uncovered gate, such as recovery planning or evidence reporting.
4. **Stop conditions.** An explanation stops when the behavior is supported. A handoff stops after reporting current state. A plan stops at an ordered, checkable list. None of these continue into implementation unless asked.

## Common misroutes to avoid

| Wrong | Right | Why |
| --- | --- | --- |
| Code Review for "does this handler check team admin?" | Security Auditor | The question is about object authorization. |
| Project Planner for "define one export slice" | Full-Stack Development (+ Security for access) | One slice is a build decision, not sequencing. |
| Code Review for "what does this stubbed test prove?" | Test-Driven Development | The question is about test evidence. |
| Deployment Engineer alone for a release with a migration | Deployment Engineer + Database Engineer | Recovery depends on schema compatibility between builds. |
| Database Engineer for a docs-only release | Deployment Engineer alone | No data change, so no data gate. |
