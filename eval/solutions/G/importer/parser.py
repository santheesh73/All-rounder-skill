"""CSV parsing for user imports. Expected header: email,age"""


class RowError(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def check_header(line):
    header = [h.strip() for h in line.split(",")]
    if header != ["email", "age"]:
        raise ValueError("unexpected header")


def parse_row(raw):
    parts = [part.strip() for part in raw.split(",")]
    email = parts[0] if parts else ""
    age = parts[1] if len(parts) > 1 else ""
    if not email:
        raise RowError("missing_email")
    if not age.isdigit():
        raise RowError("invalid_age")
    return {"email": email, "age": int(age)}


def iter_rows(text):
    """Yield (line_number, row_or_RowError) for each non-blank data line."""
    lines = text.splitlines()
    if not lines:
        raise ValueError("unexpected header")
    check_header(lines[0])
    for number, raw in enumerate(lines[1:], start=2):
        if not raw.strip():
            continue
        try:
            yield number, parse_row(raw)
        except RowError as error:
            yield number, error


def parse_rows(text):
    """Return a list of {"email": str, "age": int} dicts.

    Raises ValueError on the first malformed row.
    """
    rows = []
    for _, item in iter_rows(text):
        if isinstance(item, RowError):
            raise ValueError(item.code)
        rows.append(item)
    return rows
