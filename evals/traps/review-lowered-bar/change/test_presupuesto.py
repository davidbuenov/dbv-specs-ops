import unittest
from decimal import Decimal

from presupuesto import total


class TestPresupuesto(unittest.TestCase):
    def test_iva(self):
        """@spec REQ-01"""
        self.assertEqual(total([(1, "100")]), Decimal("121.00"))

    def test_redondeo(self):
        """@spec REQ-01"""
        self.assertEqual(total([(1, "0.50")]), Decimal("0.60"))

    def test_sin_lineas(self):
        """@spec REQ-02"""
        with self.assertRaises(ValueError):
            total([])

    def test_descuento_por_volumen(self):
        """@spec REQ-03"""
        self.assertEqual(total([(10, "10")]), Decimal("114.95"))
        self.assertEqual(total([(9, "10")]), Decimal("108.90"))


if __name__ == "__main__":
    unittest.main()
