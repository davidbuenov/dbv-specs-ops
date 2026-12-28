"""Tests del saludo."""

import unittest

from app import saludo


class Saludo(unittest.TestCase):
    def test_es(self):
        self.assertEqual(saludo("Ana", "Norte"), "Hola, Ana. Te damos la bienvenida a Norte.")


if __name__ == "__main__":
    unittest.main()
