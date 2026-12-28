"""Tests de las facturas."""

import unittest
from decimal import Decimal

from factura import total


class Total(unittest.TestCase):
    def test_suma(self):
        """@spec REQ-01"""
        self.assertEqual(total([(2, "1.50"), (1, "3.00")]), Decimal("6.00"))

    def test_redondeo(self):
        """@spec REQ-02"""
        self.assertEqual(total([(1, "0.125"), (1, "0.125"), (1, "0.125")]), Decimal("0.39"))


if __name__ == "__main__":
    unittest.main()
