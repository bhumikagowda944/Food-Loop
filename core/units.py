from decimal import Decimal


def convert(qty, from_unit, to_unit):
    if isinstance(qty, bool) or not isinstance(qty, (int, float, Decimal)):
        raise ValueError("Invalid quantity")
    if qty < 0:
        raise ValueError("Quantity cannot be negative")

    if from_unit == to_unit:
        return qty
    if (from_unit, to_unit) in [("g", "kg"), ("ml", "l")]:
        return qty / 1000
    if (from_unit, to_unit) in [("kg", "g"), ("l", "ml")]:
        return qty * 1000

    raise ValueError("Unsupported unit conversion")
