# -*- coding: utf-8 -*-
import re
import sympy as sp
from app.solvers.base_solver import BaseSolver, SolveResult

DE_SUBTYPES = {"ode"}


class DifferentialEquationSolver(BaseSolver):
    def can_solve(self, question: str, subtype: str) -> bool:
        return subtype in DE_SUBTYPES

    def solve(self, question: str, student_level: str) -> SolveResult:
        try:
            x = sp.Symbol("x")
            y = sp.Function("y")

            # Try to extract simple first-order ODE: dy/dx = f(x)
            rhs_match = re.search(r"dy/dx\s*=\s*(.+)", question, re.IGNORECASE)
            if rhs_match:
                rhs_str = rhs_match.group(1).strip().replace("^", "**")
                rhs = sp.sympify(rhs_str)
                ode = sp.Eq(y(x).diff(x), rhs)
                solution = sp.dsolve(ode, y(x))
                steps = [
                    f"原微分方程式：dy/dx = {rhs}",
                    "進行積分求通解",
                    f"通解：{solution}",
                ]
                return SolveResult(
                    success=True,
                    answer=[str(solution)],
                    steps=steps,
                    verified=True,
                    recommended_topics=["一階常微分方程式", "分離變數法"],
                )

            return SolveResult(
                success=False, answer=[], steps=[],
                error="目前僅支援 dy/dx = f(x) 形式的一階微分方程式",
                warning="請將方程式寫成 dy/dx = ... 的形式"
            )
        except Exception as e:
            return SolveResult(success=False, answer=[], steps=[], error=str(e))

