from importer.parser import RowError, iter_rows
from importer.repository import DuplicateEmailError


def import_users(text, repository):
    """Import users from CSV text into the repository.

    Returns {"imported": <count>} and, when any row fails, an "errors" list.
    """
    imported = 0
    errors = []
    for line, item in iter_rows(text):
        if isinstance(item, RowError):
            errors.append({"line": line, "error": item.code})
            continue
        try:
            repository.add(item)
        except DuplicateEmailError:
            errors.append({"line": line, "error": "duplicate_email"})
            continue
        imported += 1
    result = {"imported": imported}
    if errors:
        result["errors"] = errors
    return result
