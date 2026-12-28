"""Tests de las entradas."""

import unittest

from entradas import precio


class Precio(unittest.TestCase):
    def test_limites_de_edad(self):
        for edad, esperado in ((0, 0), (3, 0), (4, 6), (12, 6), (13, 10), (64, 10), (65, 7)):
            self.assertEqual(precio(edad), esperado, edad)

    def test_miercoles(self):
        self.assertEqual(precio(30, miercoles=True), 8)
        self.assertEqual(precio(2, miercoles=True), 0)

    def test_grupo(self):
        self.assertEqual(precio(30, grupo=9), 10)
        self.assertAlmostEqual(precio(30, grupo=10), 8)
        self.assertAlmostEqual(precio(30, miercoles=True, grupo=10), 6.4)

    def test_negativa(self):
        with self.assertRaises(ValueError):
            precio(-1)
