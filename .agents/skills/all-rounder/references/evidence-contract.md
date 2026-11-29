# Evidence contract

Report the requested outcome and what was achieved. Describe changes with paths or symbols where they help the user verify the work. For reviews, lead with supported findings ordered by impact. For analysis, distinguish observations from inferences and name assumptions that change the result.

Name the check or inspection, relevant environment or revision, and observed result. Use the quality-gate statuses for material gaps. Attribute behavior claims to the inputs and boundary actually checked. For example, explicitly supplying a null value leaves argument omission unverified.

| Outcome | Evidence to include when material |
| --- | --- |
| Implementation | Changed behavior and paths, checks that ran, open failures or unavailable checks, and any remaining risk. |
| Review | Severity, location, triggering condition, consequence, and suggested correction. Mark conditional observations and identify the evidence they need. |
| Analysis or handoff | Observed state, supported conclusions, assumptions, and uncertainty tied to the current revision. |
| Performance | Baseline, changed condition, comparable measurements, variability, and correctness results. |
| Release readiness | Candidate and target, matching check evidence, unmet release conditions, and recovery concerns. Record live outcomes only for actual authorized execution. |

Describe limitations and remaining risks that affect acceptance or a release decision. Give a next action only when it resolves a real ambiguity, verification gap, or blocker. For a small task, keep this to the outcome, evidence, and any material gap.

Support claims at the level of detail they imply. A subset of checks establishes that subset's result. Quantified performance changes require comparable measurements. Deployment claims require the observed target and health result. Security and readiness conclusions need a stated scope and supporting checks. Exclude secrets and private payloads from examples and evidence.

## Worked examples

These show the shape and level of detail. Adapt the wording, and keep small tasks shorter.

### Implementation (Standard mode)

```text
Outcome: CSV imports no longer abort on a bad row. importer/service.py collects per-row
errors; importer/parser.py now yields (line, row|RowError). Fully successful imports still
return exactly {"imported": n}.

Checks:
  PASSED unit   python -m unittest discover tests — 9 tests, incl. 5 new for missing_email,
                invalid_age, duplicate_email (repo and in-file), blank-line skip
  PASSED review final diff limited to importer/ and tests/
  NOT RUN integration  no HTTP layer in this repository

Gaps: Duplicate detection is case-insensitive by repository key; callers relying on
case-sensitive emails were not found but not ruled out.
```

### Review finding

```text
[High] api/teams.py:42 update_team — missing object authorization
  Trigger: any authenticated user PATCHes /teams/<id> for a team they are not admin of.
  Consequence: display name of any team can be changed.
  Evidence: handler loads Team.get(id) and saves; no membership/role check on this path or
            in the router middleware (routes.py:17 applies auth only).
  Fix: require team_admin(user, team) before mutation; add allow (admin of team) and deny
       (member, admin of another team) tests.
  Confidence: high for this path; upstream gateway policy not visible (conditional).
```

### Release readiness

```text
Decision: HOLD release abc123.
  FAILED  CI evidence — green run belongs to def123, not candidate abc123.
  FAILED  Recovery — migration 0042 drops legacy_label; rollback build v1.8 still reads it.
  PASSED  Config — all required keys present in prod manifest (static).
To proceed: CI on abc123; split 0042 into expand now / contract after v1.8 is retired, or
define restore of the column and data with a rehearsed procedure.
```

### Read-only analysis

```text
Observed: exports retry because handlers/export.py:31 enqueues with attempts=3 and
workers/export.py:12 re-raises exporter errors.
Inferred: the queue library retries on raised exceptions (its defaults were not available).
Unknown: backoff timing and whether attempts counts the first try — check queue config or
library docs for the installed version.
```
