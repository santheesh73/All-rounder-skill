import csv
import io


def export_rows(rows, *, include_header=True):
    """Serialize report rows (dicts with id and label) as CSV text."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    if include_header:
        writer.writerow(["id", "label"])
    for row in rows:
        writer.writerow([row["id"], row["label"]])
    return buffer.getvalue()
