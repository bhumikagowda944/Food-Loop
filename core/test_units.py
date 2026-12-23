import unittest
from .units import convert


class UnitsHelperTest(unittest.TestCase):

    def test_grams_to_kg(self):
        self.assertEqual(convert(1000, "g", "kg"), 1)

    def test_kg_to_grams(self):
        self.assertEqual(convert(2, "kg", "g"), 2000)

    def test_ml_to_litres(self):
        self.assertEqual(convert(1000, "ml", "l"), 1)

    def test_litres_to_ml(self):
        self.assertEqual(convert(2, "l", "ml"), 2000)

    def test_same_unit(self):
        self.assertEqual(convert(5, "pcs", "pcs"), 5)

    def test_invalid_conversion(self):
        with self.assertRaises(ValueError):
            convert(100, "g", "ml")


if __name__ == "__main__":
    unittest.main()