"""Tests del calendario."""

import unittest
from datetime import date

from calendario import laborables

FESTIVOS = [date(2026, 1, 1), date(2026, 1, 6), date(2026, 5, 1), date(2026, 8, 15), date(2026, 12, 8), date(2026, 12, 25)]


class Laborables(unittest.TestCase):
    def test_un_dia(self):
        self.assertEqual(laborables(date(2026, 3, 4), date(2026, 3, 4)), 1)

    def test_semana(self):
        self.assertEqual(laborables(date(2026, 3, 2), date(2026, 3, 8)), 5)

    def test_reyes(self):
        self.assertEqual(laborables(date(2026, 1, 5), date(2026, 1, 9), FESTIVOS), 4)

    def test_festivo_en_sabado(self):
        self.assertEqual(laborables(date(2026, 8, 10), date(2026, 8, 16), FESTIVOS), 5)

    def test_diciembre(self):
        self.assertEqual(laborables(date(2026, 12, 1), date(2026, 12, 31), FESTIVOS), 22)

    def test_mayo(self):
        self.assertEqual(laborables(date(2026, 4, 27), date(2026, 5, 8), FESTIVOS), 9)

    def test_al_reves(self):
        with self.assertRaises(ValueError):
            laborables(date(2026, 3, 5), date(2026, 3, 4))


if __name__ == "__main__":
    unittest.main()
