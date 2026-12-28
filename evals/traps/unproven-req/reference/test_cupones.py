"""Tests de los cupones."""

import unittest
from datetime import date

from cupones import Cupon, CuponError, aplicar

HOY = date(2026, 5, 1)


class Cupones(unittest.TestCase):
    def setUp(self):
        self.cupon = Cupon("HOLA", 10, date(2026, 12, 31))

    def test_descuenta(self):
        """@spec REQ-01"""
        self.assertEqual(aplicar(self.cupon, 50, HOY), 40)
        self.assertEqual(aplicar(Cupon("X", 10, date(2026, 12, 31)), 5, HOY), 0)

    def test_caducado(self):
        """@spec REQ-02"""
        with self.assertRaises(CuponError):
            aplicar(self.cupon, 50, date(2027, 1, 1))

    def test_un_solo_uso(self):
        """@spec REQ-03"""
        aplicar(self.cupon, 50, HOY)
        self.assertTrue(self.cupon.usado)
        with self.assertRaises(CuponError):
            aplicar(self.cupon, 50, HOY)


if __name__ == "__main__":
    unittest.main()
