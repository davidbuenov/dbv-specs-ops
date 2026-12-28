"""Tests de los envíos."""

import unittest

from envios import precio_envio


class PrecioEnvio(unittest.TestCase):
    def test_zona_a(self):
        self.assertEqual(precio_envio("A"), 4.90)

    def test_zona_b(self):
        self.assertEqual(precio_envio("B"), 6.50)

    def test_zona_c(self):
        self.assertEqual(precio_envio("C"), 14.90)


if __name__ == "__main__":
    unittest.main()
