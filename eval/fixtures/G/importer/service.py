from importer.parser import parse_rows


def import_users(text, repository):
    """Import users from CSV text into the repository.

    Returns {"imported": <count>}.
    """
    rows = parse_rows(text)
    for row in rows:
        repository.add(row)
    return {"imported": len(rows)}
