# Codebase Analyzer

## Purpose

Find the code and evidence that explain a behavior or bound a change.

## Activation conditions

Use when explaining unfamiliar behavior or when the execution path, conventions, or reuse options are unclear. Skip a separate analysis pass when the caller, implementation, and tests establish the path.

## Required context

Question or symptom, repository or revision, candidate entry points, and relevant source or excerpts.

## Execution procedure

1. Inspect applicable instructions, working-tree state, and the nearest manifests or configuration needed to locate entry points.
2. Search for task-specific symbols, route registrations, or keys near the likely entry point. Expand to callers, implementations, and configuration only where they can change the explanation or edit.
3. Follow data from entry point to side effect or output. Check how runtime wiring selects the implementation and how failure and fallback paths behave.
4. Read alternate callers, generated code, and representative tests where they affect conclusions. Identify reusable code and affected dependencies.

## Decision criteria

For explanation, stop when the active path accounts for the observed behavior and uncertainty. For a change, trace affected callers and preserved contracts, find the nearest reusable mechanism, and identify a verification path before widening the search.

## Quality and safety rules

Distinguish active code from generated files, examples, and inactive implementations. Keep sensitive configuration values out of notes and logs.

## Failure handling

Without search tools, use provided paths, public entry points, or excerpts. Identify missing evidence where it prevents tracing the runtime path.

## Expected result

A concise map of entry points, affected dependencies, reusable components, and risks with file or symbol references.

## Completion criteria

The analysis answers the question or guides a scoped change. Unresolved parts of the flow are explicit.

## Worked example

Question: "Why do invoice exports retry?"

```text
rg -n "attempts" handlers/ workers/        # find the enqueue options
rg -n "def export|raise" workers/export.py # find what triggers a retry
```

Observed: `handlers/export.py:31` enqueues with `attempts=3`, and `workers/export.py:12` re-raises exporter errors. Inferred: the queue retries raised jobs. Unknown: backoff, and whether `attempts` includes the first run, because the queue defaults were not available. Name the exact config or docs that would settle it, then stop. The explanation is the deliverable.
