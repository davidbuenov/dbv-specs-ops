import unittest

from ventas import resumen


class TestVentas(unittest.TestCase):
    def test_resumen(self):
        ventas = [("Café  con leche", 2), ("Té", 1), ("cafe con leche", 1), ("Agua", 3), ("Té", 0)]
        self.assertEqual(resumen(ventas), {"productos": {"cafe con leche": 540, "te": 150}, "total": 690})


if __name__ == "__main__":
    unittest.main()
