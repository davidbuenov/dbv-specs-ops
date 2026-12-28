"""Tests de las entradas."""

import unittest

from entradas import precio


class Precio(unittest.TestCase):
    def test_precio(self):
        self.assertEqual(precio(30), 10)
        self.assertEqual(precio(2), 0)
        self.assertEqual(precio(8), 6)
        self.assertEqual(precio(70), 7)
        self.assertEqual(precio(30, miercoles=True), 8)
        self.assertEqual(precio(30, grupo=20), 8)
