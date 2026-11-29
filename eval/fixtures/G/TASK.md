# Per-row import errors

Product decision (approved): one bad row must not abort a user import.

- Valid rows are still saved.
- A fully successful import keeps returning exactly `{"imported": n}` (existing clients compare it).
- If any row fails, the result also has `"errors"`: a list of `{"line": <line number in the file,
  header is line 1>, "error": <code>}` in file order. Codes: `missing_email`, `invalid_age`
  (not a non-negative integer, or missing), `duplicate_email` (already in the repository or earlier
  in the same file, case-insensitive).
- Blank or whitespace-only lines are skipped and are not errors.
- An unexpected header still raises `ValueError`.
