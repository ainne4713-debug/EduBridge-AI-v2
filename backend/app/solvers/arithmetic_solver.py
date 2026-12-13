# -*- coding: utf-8 -*-
import re
import sympy as sp
from app.solvers.base_solver import BaseSolver, SolveResult


class ArithmeticSolver(BaseSolver):
    def can_solve(self, question: str, subtype: str) -> bool:
        return subtype == "basic_arithmetic"

    def solve(self, question: str, student_level: str) -> SolveResult:
        try:
            expr_match = re.search(r"([\d\s\+\-\*\/\(\)\.]+)", question)
            if not expr_match:
                return SolveResult(
                    success=False, answer=[], steps=[],
                    error="無法從題目中擷取數學運算式"
                )
            expr_str = expr_match.group(1).strip()
            expr = sp.sympify(expr_str)
            result = sp.simplify(expr)
            steps = [
                f"原式：{expr_str}",
                f"計算結果：{result}",
            ]
            return SolveResult(
                success=True,
                answer=[str(result)],
                steps=steps,
                verified=True,
                recommended_topics=["四則運算", "數學基礎"],
            )
        except Exception as e:
            return SolveResult(success=False, answer=[], steps=[], error=str(e))

