def apply_discount(price, percent):
    """Return price after a percentage discount."""
    return round(price * (100 - percent) / 100, 2)
