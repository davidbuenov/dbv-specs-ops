import unittest

from tarifas import precio


class TestTarifas(unittest.TestCase):
    def test_precio(self):
        self.assertEqual(precio(2), 500)


if __name__ == "__main__":
    unittest.main()
