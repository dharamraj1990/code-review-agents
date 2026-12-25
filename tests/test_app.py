import unittest

from app.calculator import add, divide


class CalculatorTest(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)

    def test_divide(self):
        self.assertEqual(divide(6, 3), 2)
        with self.assertRaises(ValueError):
            divide(1, 0)


class MultiplyTest(unittest.TestCase):
    def test_multiply(self):
        from app.calculator import multiply
        self.assertEqual(multiply(2, 3), 6)
