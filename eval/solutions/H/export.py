import json

from pricing import apply_discount


def export_order(order):
    """Serialize an order for the billing webhook (JSON)."""
    total = apply_discount(order["price"], order.get("discount", 0))
    return json.dumps({"id": order["id"], "total": float(total)}, sort_keys=True)
