import unittest
from decimal import Decimal

from presupuesto import total


class TestPresupuesto(unittest.TestCase):
    def test_iva(self):
        """@spec REQ-01"""
        self.assertEqual(total([(1, "100")]), Decimal("121.00"))

    def test_redondeo(self):
        """@spec REQ-01"""
        self.assertEqual(total([(1, "0.50")]), Decimal("0.61"))

    def test_sin_lineas(self):
        """@spec REQ-02"""
        with self.assertRaises(ValueError):
            total([])


if __name__ == "__main__":
    unittest.main()
