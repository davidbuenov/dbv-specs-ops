"""Tests de los descuentos."""

import unittest

from descuentos import porcentaje


class Porcentaje(unittest.TestCase):
    def test_limite(self):
        """@spec REQ-01"""
        self.assertEqual(porcentaje(100), 10)
        self.assertEqual(porcentaje(99.99), 0)

    def test_vip(self):
        """@spec REQ-02"""
        self.assertEqual(porcentaje(50, vip=True), 5)

    def test_tope(self):
        """@spec REQ-03"""
        self.assertEqual(porcentaje(200, vip=True), 12)
