def build_report(role, records):
    """Return customer record labels in input order.

    `role` is supplied by the trusted server-side session.
    Only the admin role may build a report.
    """
    if role != "admin":
        raise PermissionError("admin role required")
    return [record["label"] for record in records]
