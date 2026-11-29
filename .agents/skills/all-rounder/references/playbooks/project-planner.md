# Project Planner

## Purpose

Turn a requested outcome into an ordered sequence of verifiable implementation steps.

## Activation conditions

Use for a new initiative, a multi-step change, or work with dependencies across people or systems. For a small reversible edit, use a short acceptance check and proceed.

## Required context

Requested outcome, hard constraints, affected users or callers, existing capabilities, dependencies, deadlines, and authority needed for delivery.

## Execution procedure

1. State the behavior that changes and identify current behavior users rely on.
2. Put each acceptance criterion at an observable entry point. Include failure and compatibility criteria when they change design or delivery order.
3. Investigate uncertainties that could change the plan. Check existing capabilities before assuming a new dependency or rewrite.
4. Order slices by dependency, uncertainty, and impact. Resolve unknowns that could invalidate later work first. Give each slice an output and a check. Mark blocked steps and advance independent, authorized implementation.

## Decision criteria

Use a checklist when the sequence is obvious, milestones when work crosses dependencies or owners, and a bounded investigation when evidence could invalidate the plan.

## Quality and safety rules

Keep estimates conditional on known inputs. Record assumptions and their consequences. Keep implementation within the requested scope.

## Failure handling

When key inputs are missing, continue independent work under reversible assumptions. Ask about decisions that change scope, feasibility, or permissions.

## Expected result

An actionable plan with dependencies, acceptance criteria, and material delivery risks.

## Completion criteria

Every step advances an acceptance criterion and blocking decisions are visible. If the user requested implementation, continue into execution.

## Worked example

Request: "Plan CSV import with row-level errors. The parser exists; the schema change needs separate review."

1. Slice 1 is the error contract: response shape for partial failure, line numbering, error codes. Check: contract review with the API owner.
2. Slice 2 is the parser change that yields per-row results. Check: unit tests for blank, malformed, and valid rows.
3. Slice 3 is persistence of the failed-row report, which is **blocked on schema review**. Check: migration review (Database Engineer).
4. Slice 4 is the UI surface for errors. Check: browser test of the partial-failure state.

Open decision: should a partial import commit valid rows or roll back all of them? This decides slice 3's transaction scope, so resolve it first.
