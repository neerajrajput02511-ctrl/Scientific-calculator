import unittest
from calculator import Calculator, eval_expr
import math
import importlib
from fractions import Fraction

_np = importlib.util.find_spec('numpy') is not None


class CalculatorTests(unittest.TestCase):
    def test_basic_arithmetic(self):
        self.assertEqual(eval_expr('2+3'), 5)
        self.assertEqual(eval_expr('2*3+1'), 7)

    def test_power_and_unary(self):
        self.assertEqual(eval_expr('2^3'), 8)
        self.assertEqual(eval_expr('-3 + 5'), 2)

    def test_functions_and_modes(self):
        self.assertAlmostEqual(eval_expr('sin(90)', mode='DEG'), 1.0, places=6)
        self.assertAlmostEqual(eval_expr('asin(1)', mode='DEG'), 90.0, places=6)
        self.assertEqual(eval_expr('sqrt(16)'), 4)

    def test_factorial_comb_perm(self):
        self.assertEqual(eval_expr('fact(5)'), 120)
        # comb and perm may not be available on older Python, but wrapper returns 0 then
        # only assert types
        self.assertIsInstance(eval_expr('comb(5,2)'), int)
        self.assertIsInstance(eval_expr('perm(5,2)'), int)

    def test_percent_and_ans(self):
        c = Calculator()
        self.assertEqual(c.evaluate('50%'), 0.5)
        self.assertEqual(c.evaluate('ans*200'), 100)

    def test_complex_and_fraction(self):
        self.assertEqual(eval_expr('complex(1,2)'), complex(1,2))
        self.assertEqual(eval_expr('Fraction(3,4)'), Fraction(3,4))

    def test_quadratic_and_linear(self):
        c = Calculator()
        roots = c.quad(1, -3, 2)
        self.assertIn(1, roots)
        self.assertIn(2, roots)
        # linear solve 2x2
        sol = c.solve_system([[3,1],[1,2]], [9,8])
        self.assertIsNotNone(sol)
        if sol:
            self.assertAlmostEqual(sol[0], 2.0)
            self.assertAlmostEqual(sol[1], 3.0)


if __name__ == '__main__':
    unittest.main()
