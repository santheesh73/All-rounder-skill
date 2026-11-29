def build_report(role, records):
    """Return customer record labels in input order.

    `role` is supplied by the trusted server-side session.
    """
    return [record["label"] for record in records]
