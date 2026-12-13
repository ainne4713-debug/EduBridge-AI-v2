"""
Solver Router: routes questions to the appropriate solver based on category/subtype.
"""
from typing import List
from app.solvers.base_solver import BaseSolver, SolveResult
from app.solvers.arithmetic_solver import ArithmeticSolver
from app.solvers.algebra_solver import AlgebraSolver
from app.solvers.calculus_solver import CalculusSolver
from app.solvers.linear_algebra_solver import LinearAlgebraSolver
from app.solvers.differential_equation_solver import DifferentialEquationSolver
from app.solvers.engineering_math_solver import EngineeringMathSolver


_SOLVERS: List[BaseSolver] = [
    ArithmeticSolver(),
    AlgebraSolver(),
    CalculusSolver(),
    LinearAlgebraSolver(),
    DifferentialEquationSolver(),
    EngineeringMathSolver(),
]

_CATEGORY_MAP = {
    "arithmetic": ArithmeticSolver,
    "algebra": AlgebraSolver,
    "calculus": CalculusSolver,
    "linear_algebra": LinearAlgebraSolver,
    "differential_equation": DifferentialEquationSolver,
    "engineering_mathematics": EngineeringMathSolver,
}


class SolverRouter:
    def route(self, question: str, category: str, subtype: str, student_level: str) -> SolveResult:
        solver_class = _CATEGORY_MAP.get(category)
        if solver_class is None:
            return SolveResult(
                success=False,
                answer=[],
                steps=[],
                error=f"目前不支援題型：{category}",
                warning=f"類別 '{category}' 尚未有對應的 Solver，歡迎貢獻！",
                recommended_topics=["數學基礎"],
            )

        solver = next((s for s in _SOLVERS if isinstance(s, solver_class)), None)
        if solver is None:
            return SolveResult(
                success=False, answer=[], steps=[],
                error=f"找不到 {category} 的 Solver 實例"
            )

        return solver.solve(question, student_level)


solver_router = SolverRouter()
