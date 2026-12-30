import unittest
from decimal import Decimal

from .units import convert


class UnitsHelperTest(unittest.TestCase):
    def test_every_pair(self):
        cases = [
            ("750", "g", "kg", "0.75"),
            ("2", "kg", "g", "2000"),
            ("500", "ml", "l", "0.5"),
            ("3", "l", "ml", "3000"),
        ]
        for qty, start, end, expected in cases:
            result = convert(Decimal(qty), start, end)
            self.assertEqual(result, Decimal(expected))

    def test_same_unit(self):
        self.assertEqual(convert(5, "pcs", "pcs"), 5)

    def test_invalid_conversion(self):
        with self.assertRaises(ValueError):
            convert(100, "g", "ml")

    def test_text_and_negative(self):
        for bad in ["abc", -1]:
            with self.assertRaises(ValueError):
                convert(bad, "g", "kg")
    