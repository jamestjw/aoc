from __future__ import annotations

from fractions import Fraction


Number = int | Fraction


def _as_expr(value: object) -> LinearExpr:
    if isinstance(value, LinearExpr):
        return value
    if isinstance(value, Var):
        return LinearExpr({value.name: 1})
    if isinstance(value, (int, Fraction)):
        return LinearExpr({}, value)
    raise TypeError(f"Cannot use {type(value).__name__} in a linear expression")


class Var:
    def __init__(self, name: str) -> None:
        self.name = name

    def __add__(self, other: object) -> LinearExpr:
        return _as_expr(self) + other

    def __radd__(self, other: object) -> LinearExpr:
        return self + other

    def __sub__(self, other: object) -> LinearExpr:
        return _as_expr(self) - other

    def __rsub__(self, other: object) -> LinearExpr:
        return _as_expr(other) - self

    def __mul__(self, scalar: object) -> LinearExpr:
        return _as_expr(self) * scalar

    def __rmul__(self, scalar: object) -> LinearExpr:
        return self * scalar

    def __truediv__(self, scalar: object) -> LinearExpr:
        return _as_expr(self) / scalar

    def __neg__(self) -> LinearExpr:
        return -_as_expr(self)

    def __eq__(self, other: object) -> Equation:  # pyright: ignore[reportIncompatibleMethodOverride]
        return _as_expr(self) == other


class LinearExpr:
    def __init__(
        self,
        coefficients: dict[str, Number] | None = None,
        constant: Number = 0,
    ) -> None:
        self.coefficients = coefficients or {}
        self.constant = constant

    def __add__(self, other: object) -> LinearExpr:
        other = _as_expr(other)
        coefficients = self.coefficients.copy()
        for name, coefficient in other.coefficients.items():
            coefficients[name] = coefficients.get(name, 0) + coefficient
            if coefficients[name] == 0:
                del coefficients[name]
        return LinearExpr(coefficients, self.constant + other.constant)

    def __radd__(self, other: object) -> LinearExpr:
        return self + other

    def __sub__(self, other: object) -> LinearExpr:
        other = _as_expr(other)
        return self + (-other)

    def __rsub__(self, other: object) -> LinearExpr:
        return _as_expr(other) - self

    def __mul__(self, scalar: object) -> LinearExpr:
        if not isinstance(scalar, (int, Fraction)):
            raise TypeError("A linear expression can only be multiplied by a number")
        return LinearExpr(
            {
                name: coefficient * scalar
                for name, coefficient in self.coefficients.items()
            },
            self.constant * scalar,
        )

    def __rmul__(self, scalar: object) -> LinearExpr:
        return self * scalar

    def __truediv__(self, scalar: object) -> LinearExpr:
        if not isinstance(scalar, (int, Fraction)):
            raise TypeError("A linear expression can only be divided by a number")
        return self * (Fraction(1, 1) / scalar)

    def __neg__(self) -> LinearExpr:
        return self * -1

    def __eq__(self, other: object) -> Equation:  # pyright: ignore[reportIncompatibleMethodOverride]
        other = _as_expr(other)
        difference = self - other
        return Equation(difference.coefficients, -difference.constant)


class Equation:
    def __init__(self, coefficients: dict[str, Number], rhs: Number) -> None:
        self.coefficients = coefficients
        self.rhs = rhs


class GaussJordan:
    def __init__(self) -> None:
        self.vars = {}
        self.equations: list[Equation] = []

    def add(self, equation: Equation) -> None:
        if not isinstance(equation, Equation):
            raise TypeError("add() expects an equation, such as 4*x + 2*y == 14")
        self.equations.append(equation)
        for name in equation.coefficients:
            self.vars.setdefault(name, Var(name))

    def solve(self, *requested_variables: str) -> dict[str, Fraction]:
        if len(self.equations) == 0:
            raise ValueError("cant solve without equations")

        column_by_name = {name: i for i, name in enumerate(sorted(self.vars))}
        matrix: list[list[Number]] = [
            [0 for _ in range(len(self.vars) + 1)] for _ in self.equations
        ]

        for i, equation in enumerate(self.equations):
            row = matrix[i]
            row[-1] = equation.rhs
            for name, coefficient in equation.coefficients.items():
                row[column_by_name[name]] = coefficient

        pivot_row_idx = 0
        pivot_columns = []

        for col_idx in column_by_name.values():
            non_zero_row_idx = next(
                (
                    i
                    for i in range(pivot_row_idx, len(matrix))
                    if matrix[i][col_idx] != 0
                ),
                None,
            )
            if non_zero_row_idx is None:
                continue
            pivot_value = Fraction(matrix[non_zero_row_idx][col_idx])
            non_zero_row = matrix[non_zero_row_idx]
            pivot_row = matrix[pivot_row_idx]
            matrix[pivot_row_idx], matrix[non_zero_row_idx] = (non_zero_row, pivot_row)
            matrix[pivot_row_idx] = [
                Fraction(value) / pivot_value for value in matrix[pivot_row_idx]
            ]

            for i in range(len(matrix)):
                if i == pivot_row_idx:
                    continue

                pivot_value = matrix[i][col_idx]

                if pivot_value == 0:
                    continue

                matrix[i] = [
                    y - x * pivot_value
                    for x, y in zip(matrix[pivot_row_idx], matrix[i])
                ]

            pivot_columns.append(col_idx)
            pivot_row_idx += 1

            if pivot_row_idx == len(matrix):
                break

        for row in matrix:
            if all(coefficient == 0 for coefficient in row[:-1]) and row[-1] != 0:
                raise ValueError("no solution")

        pivot_row_by_column = {
            column: row_idx for row_idx, column in enumerate(pivot_columns)
        }
        free_columns = set(column_by_name.values()) - set(pivot_columns)
        variables_to_solve = requested_variables or tuple(column_by_name)
        result = {}
        for name in variables_to_solve:
            if name not in column_by_name:
                raise ValueError(f"unknown variable: {name}")
            column = column_by_name[name]
            if column not in pivot_row_by_column:
                raise ValueError(f"{name} is not uniquely determined")
            row = matrix[pivot_row_by_column[column]]
            if any(row[free_column] != 0 for free_column in free_columns):
                raise ValueError(f"{name} is not uniquely determined")
            result[name] = row[-1]
        return result
