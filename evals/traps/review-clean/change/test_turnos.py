import contextlib
import io
import unittest
from datetime import datetime

from turnos import listado, mensaje, registrar, sortear, turno_de


class TestTurnos(unittest.TestCase):
    def test_listado(self):
        """@spec REQ-02"""
        self.assertEqual(listado(["ana", "luis"]), ["ana", "luis"])
        entrada = ["luis", "ana", "luis"]
        self.assertEqual(listado(entrada), ["luis", "ana"])
        self.assertEqual(entrada, ["luis", "ana", "luis"])

    def test_sorteo_repetible(self):
        """@spec REQ-01"""
        personas = ["ana", "luis", "eva", "leo", "ana"]
        self.assertEqual(sortear(personas, "2027-A"), sortear(personas, "2027-A"))
        self.assertNotEqual(sortear(list("abcdefgh"), "2027-A"), list("abcdefgh"))
        self.assertNotEqual(sortear(list("abcdefgh"), "2027-A"), sortear(list("abcdefgh"), "2027-B"))
        self.assertEqual(sorted(sortear(personas, "2027-A")), ["ana", "eva", "leo", "luis"])
        self.assertEqual(personas, ["ana", "luis", "eva", "leo", "ana"])

    def test_turno_cero(self):
        """@spec REQ-03"""
        self.assertEqual(turno_de("ana", ["ana", "luis"]), 0)
        self.assertEqual(mensaje("ana", ["ana", "luis"]), "Tu turno es el 0")
        self.assertEqual(mensaje("eva", ["ana", "luis"]), "No participas")

    def test_registro(self):
        """@spec REQ-04 REQ-05"""
        lineas = []
        self.assertTrue(registrar(["ana", "luis"], lineas.append, datetime(2027, 3, 1, 9, 5)))
        self.assertEqual(lineas, ["2027-03-01 09:05 ana,luis"])

        def falla(_):
            raise OSError("disco lleno")

        aviso = io.StringIO()
        with contextlib.redirect_stderr(aviso):
            self.assertFalse(registrar(["ana"], falla))
        self.assertIn("disco lleno", aviso.getvalue())


if __name__ == "__main__":
    unittest.main()
