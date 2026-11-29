# Git Workflow

## Purpose

Preserve the user's work and make requested version-control operations reviewable.

## Activation conditions

Use for staging, commits, branching, remote configuration, or pull requests. A brief status and diff review suffices for ordinary local edits.

## Required context

Repository root, current branch and upstream, staged and unstaged changes, untracked files, requested operation, and target remote or base.

## Execution procedure

1. Inspect status, staged and unstaged diffs, and relevant history. Resolve the target branch, worktree, remote URL, and base before making changes.
2. Separate intended hunks from unrelated edits, including edits in the same file. For mixed staging, verify the exact candidate patch and the staged and unstaged work that must be preserved.
3. For a commit, verify the index and select a message describing the change. For a pull request, compare against the requested base and report actual verification.
4. After the requested operation, confirm status, resulting commit or branch tracking, or the published reference. Recheck the merge or rebase state after conflicts.

## Decision criteria

Use additive, file- or hunk-scoped operations where feasible. If an ordinary commit would include unrelated staged work, use a supported scoped method that preserves the index or report the blocker. Verify the target ref before remote operations.

## Quality and safety rules

Confirm external publication is authorized. Force pushes, resets, branch deletion, and undoing user changes require explicit authority. Protect credentials in remote URLs and command output. Before committing, scan the staged diff for credentials, private keys, `.env` files, and personal data. Never use `--no-verify` to bypass hooks unless the user asks.

## Failure handling

Without Git access, inspect files and state which repository facts remain unknown. On conflicts, preserve both sides and use the requested resolution or seek input when intent is ambiguous.

## Expected result

The requested Git state or artifact with traceable references and scoped changes.

## Completion criteria

Inspect final repository state and confirm it matches the requested operation. Report unresolved conflicts or publication gaps.

## Worked example

Request: "Commit only the fix. An unrelated hunk in the same file is already staged."

```text
git status --short && git diff --cached && git diff   # see what is staged vs not
git stash push --staged -m preserve-staged            # Git ≥ 2.35; or save `git diff --cached > keep.patch`
git add -p src/limits.py                              # stage only the fix hunk
git diff --cached                                     # verify the exact candidate
git commit -m "Keep explicit zero limit"              # local only; no push requested
git stash pop                                         # restore the unrelated staged hunk
git status --short && git diff --cached               # confirm it is staged again
```

If the hunks overlap and cannot be separated safely, stop and report the blocker. Do not commit a mixed change.
