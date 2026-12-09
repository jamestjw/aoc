import unittest
from fractions import Fraction

from lib.linalg.gauss_jordan import GaussJordan, Var


class GaussJordanTests(unittest.TestCase):
    def test_expression_builds_equation(self):
        x, y = Var("x"), Var("y")
        equation = 4 * x + 2 * y == 14

        self.assertEqual(equation.coefficients, {"x": 4, "y": 2})
        self.assertEqual(equation.rhs, 14)

    def test_solve_unique_solution(self):
        x, y = Var("x"), Var("y")
        solver = GaussJordan()
        solver.add(4 * x + 2 * y == 14)
        solver.add(3 * x + 4 * y == 11)

        solution = solver.solve()

        self.assertAlmostEqual(solution["x"], 3.4)
        self.assertAlmostEqual(solution["y"], 0.2)

    def test_solve_keeps_fractional_results_exact(self):
        x, y = Var("x"), Var("y")
        solver = GaussJordan()
        solver.add(2 * x + y == 1)
        solver.add(x - y == 0)

        self.assertEqual(
            solver.solve(),
            {"x": Fraction(1, 3), "y": Fraction(1, 3)},
        )

    def test_expression_division_is_exact(self):
        x = Var("x")
        solver = GaussJordan()
        solver.add(x / 3 == Fraction(1, 2))

        self.assertEqual(solver.solve(), {"x": Fraction(3, 2)})

    def test_solve_with_pivot_row_swap(self):
        x, y = Var("x"), Var("y")
        solver = GaussJordan()
        solver.add(y == 2)
        solver.add(x == 1)

        self.assertEqual(solver.solve(), {"x": 1.0, "y": 2.0})

    def test_solve_three_by_three_system(self):
        x, y, z = Var("x"), Var("y"), Var("z")
        solver = GaussJordan()
        solver.add(2 * x + y - z == 1)
        solver.add(-3 * x - y + 2 * z == 1)
        solver.add(-2 * x + y + 2 * z == 6)

        self.assertEqual(solver.solve(), {"x": 1.0, "y": 2.0, "z": 3.0})

    def test_solve_rejects_inconsistent_system(self):
        x = Var("x")
        solver = GaussJordan()
        solver.add(x == 1)
        solver.add(x == 2)

        with self.assertRaisesRegex(ValueError, "no solution"):
            solver.solve()

    def test_solve_rejects_non_unique_solution(self):
        x, y = Var("x"), Var("y")
        solver = GaussJordan()
        solver.add(x + y == 3)

        with self.assertRaisesRegex(ValueError, "not uniquely determined"):
            solver.solve()

    def test_solve_selected_variable_in_underdetermined_system(self):
        x, y = Var("x"), Var("y")
        solver = GaussJordan()
        solver.add(x == 2)
        solver.add(y == 3)
        solver.add(y + Var("z") == 5)

        self.assertEqual(solver.solve("x"), {"x": 2.0})

    def test_solve_requires_equations(self):
        with self.assertRaises(ValueError):
            GaussJordan().solve()

    def test_add_rejects_non_equation(self):
        with self.assertRaises(TypeError):
            GaussJordan().add(3)  # pyright: ignore[reportArgumentType]


if __name__ == "__main__":
    unittest.main()
