import re


def slugify(text):
    """Lowercase, replace runs of non-alphanumerics with '-', trim '-' at both ends."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
