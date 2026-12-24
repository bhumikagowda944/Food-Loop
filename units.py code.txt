def convert(qty, from_unit, to_unit):
    """
    Convert quantities between supported units.
    """

    from_unit = from_unit.lower().strip()
    to_unit = to_unit.lower().strip()

    valid_units = ["g", "kg", "ml", "l", "pcs"]

    if from_unit not in valid_units or to_unit not in valid_units:
        raise ValueError("Invalid unit")

    if from_unit == to_unit:
        return qty

    conversions = {
        ("g", "kg"): 0.001,
        ("kg", "g"): 1000,
        ("ml", "l"): 0.001,
        ("l", "ml"): 1000,
    }

    conversion = (from_unit, to_unit)

    if conversion not in conversions:
        raise ValueError("Unsupported unit conversion")

    return qty * conversions[conversion]