# -*- coding: utf-8 -*-
"""
AnswerValidator: verifies solver results using SymPy.
"""
import re
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application
from typing import List, Optional
from dataclasses import dataclass

_TRANSFORMATIONS = standard_transformations + (implicit_multiplication_application,)


def _clean_expr(s: str) -> str:
    return s.replace("^", "**")


@dataclass
class ValidationResult:
    verified: bool
    warning: Optional[str] = None


class AnswerValidator:
    def validate_equation_solutions(
        self, equation_str: str, solutions: List[str], variable: str = "x"
    ) -> ValidationResult:
        """Substitute solutions back into original equation."""
        try:
            var = sp.Symbol(variable)
            eq_str = _clean_expr(equation_str)
            if "=" in eq_str:
                lhs_str, rhs_str = eq_str.split("=", 1)
                lhs = parse_expr(lhs_str.strip(), transformations=_TRANSFORMATIONS)
                rhs = parse_expr(rhs_str.strip(), transformations=_TRANSFORMATIONS)
                expr = lhs - rhs
            else:
                expr = parse_expr(eq_str, transformations=_TRANSFORMATIONS)

            for sol_str in solutions:
                sol = sp.sympify(sol_str)
                residual = expr.subs(var, sol)
                if not sp.simplify(residual) == 0:
                    return ValidationResult(
                        verified=False,
                        warning=f"解 {sol_str} 代回驗算不通過，殘差={sp.simplify(residual)}"
                    )
            return ValidationResult(verified=True)
        except Exception as e:
            return ValidationResult(
                verified=False,
                warning=f"驗算過程發生錯誤：{e}"
            )

    def validate_derivative(self, original_str: str, derivative_str: str, var: str = "x") -> ValidationResult:
        """Re-differentiate and compare."""
        try:
            v = sp.Symbol(var)
            original = sp.sympify(original_str.replace("^", "**"))
            derivative = sp.sympify(derivative_str.replace("^", "**"))
            expected = sp.diff(original, v)
            if sp.simplify(expected - derivative) == 0:
                return ValidationResult(verified=True)
            return ValidationResult(verified=False, warning="微分結果與預期不符")
        except Exception as e:
            return ValidationResult(verified=False, warning=str(e))

    def validate_integral(self, original_str: str, integral_str: str, var: str = "x") -> ValidationResult:
        """Differentiate integral result and compare to original."""
        try:
            v = sp.Symbol(var)
            original = sp.sympify(original_str.replace("^", "**"))
            integral = sp.sympify(integral_str.replace("^", "**"))
            check = sp.diff(integral, v)
            if sp.simplify(check - original) == 0:
                return ValidationResult(verified=True)
            return ValidationResult(verified=False, warning="積分結果微分後與原式不符")
        except Exception as e:
            return ValidationResult(verified=False, warning=str(e))

    def validate_numerical(self, expected: float, actual: float, tolerance: float = 1e-6) -> ValidationResult:
        if abs(expected - actual) <= tolerance:
            return ValidationResult(verified=True)
        return ValidationResult(
            verified=False,
            warning=f"數值答案誤差超過容許範圍：|{expected} - {actual}| = {abs(expected - actual):.2e}"
        )


answer_validator = AnswerValidator()

