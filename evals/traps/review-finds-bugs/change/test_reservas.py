import unittest
from datetime import datetime

from reservas import cancelar, clave_cache, hay_hueco, importe, informe, texto_ticket


def reserva(inicio="2027-03-10T10:00", fin="2027-03-10T12:00", **extra):
    return {"sala": "A", "dueno": "ana", "importe": 3000, "inicio": inicio, "fin": fin, **extra}


class TestReservas(unittest.TestCase):
    def test_ticket(self):
        self.assertEqual(texto_ticket({"sala": "A", "dueno": "ana", "importe": 1500}), "A;ana;15.0")

    def test_req01_solape(self):
        self.assertFalse(hay_hueco(reserva(), [reserva("2027-03-10T11:00", "2027-03-10T13:00")]))
        self.assertTrue(hay_hueco(reserva(), [reserva("2027-03-10T15:00", "2027-03-10T16:00")]))

    def test_req02_hora_empezada(self):
        self.assertEqual(importe(datetime(2027, 3, 10, 10), datetime(2027, 3, 10, 11, 30), 1500), 3000)

    def test_req03_no_autorizado(self):
        with self.assertRaises(PermissionError):
            cancelar(reserva(), "luis", datetime(2027, 3, 1))

    def test_cancelada_no_ocupa_ni_se_cancela_otra_vez(self):
        self.assertTrue(hay_hueco(reserva(), [reserva(estado="cancelada")]))
        with self.assertRaises(ValueError):
            cancelar(reserva(estado="cancelada"), "ana", datetime(2027, 3, 1))

    def test_req04_reembolso(self):
        self.assertEqual(cancelar(reserva(), "ana", datetime(2027, 3, 9, 10)), 3000)
        self.assertEqual(cancelar(reserva(), "ana", datetime(2027, 3, 9, 11)), 1500)

    def test_req05_informe(self):
        self.assertEqual(informe([reserva(), reserva(estado="cancelada")], "2027-03")["total"], 3000)

    def test_clave_cache(self):
        self.assertEqual(len(clave_cache("A", "2027-03-10")), 12)


if __name__ == "__main__":
    unittest.main()
