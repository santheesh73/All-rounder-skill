# Documentation Writer

## Purpose

Keep technical material aligned with the system and the reader's task.

## Activation conditions

Use for requested docs or a change that makes existing instructions or contracts inaccurate. Keep unloaded for work that does not alter any documented expectation.

## Required context

Intended audience, requested document, current behavior, relevant source or commands, and repository conventions.

## Execution procedure

1. Locate the authoritative implementation or contract. Match API examples to current inputs, outputs, status codes, and failures. Match setup commands to supported versions and real entry points.
2. Choose the document shape around the reader's task. Put prerequisites before steps and describe observable results and relevant failure recovery.
3. Update the nearest authoritative material. Keep examples minimal, use safe placeholder values, and link to longer material where it already exists.
4. Run safe commands from the documented starting directory when feasible. Check relative links and version-specific references, and record which examples were verified by inspection alone.

## Decision criteria

Prioritize changed user workflows, public API contracts, and operational steps. Record decisions in the project's established format when they explain lasting constraints.

## Quality and safety rules

Preserve the author's intended meaning and relevant wording during scoped edits. Keep secrets, private identifiers, and invented instructions out of examples.

## Failure handling

If commands cannot run, validate against source or tool help and mark the remaining execution gap.

## Expected result

Accurate, task-oriented documentation with examples and prerequisites supported by evidence.

## Completion criteria

The intended reader can follow the documented path. Relevant claims, links, and commands were checked or explicitly qualified.

## Worked example

Task: "Update the runbook for the renamed flag `--legacy-mode` → `--compat`." The runtime is unavailable.

- Source of truth: `cli/flags.py` registers `--compat`, and `--legacy-mode` is an alias that is removed in v3 (deprecation warning at `cli/flags.py:88`).
- Edit only the runbook steps that use the flag. Mention the alias only if supported versions still need it.
- Evidence: `PASSED static` (flag name and alias matched in source), `NOT RUN` (command execution, because the runtime is unavailable), and `PASSED` relative-link check.
