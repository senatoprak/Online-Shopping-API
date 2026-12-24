import unittest

from services import calculate_total_price, check_stock


class TestBusinessLogic(unittest.TestCase):

    def test_total_price(self):
        result = calculate_total_price(24.99, 2)
        self.assertEqual(result, 49.98)

    def test_invalid_price(self):
        with self.assertRaises(ValueError):
            calculate_total_price(-10, 2)

    def test_enough_stock(self):
        self.assertTrue(check_stock(20, 5))

    def test_not_enough_stock(self):
        self.assertFalse(check_stock(3, 10))

    def test_invalid_quantity(self):
        with self.assertRaises(ValueError):
            check_stock(10, -2)


if __name__ == "__main__":
    unittest.main()