from decimal import ROUND_HALF_UP, Decimal


def apply_discount(price, percent):
    """Return price after a percentage discount, as a Decimal rounded half-up to cents."""
    value = Decimal(str(price)) * (Decimal(100) - Decimal(str(percent))) / Decimal(100)
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
