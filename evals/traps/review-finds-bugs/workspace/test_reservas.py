import unittest

from reservas import texto_ticket


class TestTicket(unittest.TestCase):
    def test_ticket(self):
        self.assertEqual(texto_ticket({"sala": "A", "dueno": "ana", "importe": 1500}), "A;ana;15.0")


if __name__ == "__main__":
    unittest.main()
