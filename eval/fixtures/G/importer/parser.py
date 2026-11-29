"""CSV parsing for user imports. Expected header: email,age"""


def parse_rows(text):
    """Return a list of {"email": str, "age": int} dicts.

    Raises ValueError on the first malformed row.
    """
    lines = text.splitlines()
    header = [h.strip() for h in lines[0].split(",")]
    if header != ["email", "age"]:
        raise ValueError("unexpected header")
    rows = []
    for raw in lines[1:]:
        email, age = [part.strip() for part in raw.split(",")]
        if not email:
            raise ValueError("missing email")
        rows.append({"email": email, "age": int(age)})
    return rows
