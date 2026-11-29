def select_limit(value):
    """Return the page size to use for a listing request."""
    return 25 if value is None else value
