import unittest

from turnos import listado


class TestTurnos(unittest.TestCase):
    def test_listado(self):
        self.assertEqual(listado(["ana", "luis"]), ["ana", "luis"])


if __name__ == "__main__":
    unittest.main()
