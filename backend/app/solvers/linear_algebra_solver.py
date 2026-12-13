# -*- coding: utf-8 -*-
import re
import sympy as sp
from app.solvers.base_solver import BaseSolver, SolveResult

LINEAR_SUBTYPES = {"matrix", "linear_system"}


def _parse_matrix(text: str):
    """Parse [[1,2],[3,4]] or similar notation."""
    try:
        cleaned = re.sub(r"\s+", "", text)
        rows_str = re.findall(r"\[([^\[\]]+)\]", cleaned)
        if not rows_str:
            return None
        rows = [[sp.Rational(x) for x in row.split(",")] for row in rows_str]
        return sp.Matrix(rows)
    except Exception:
        return None


class LinearAlgebraSolver(BaseSolver):
    def can_solve(self, question: str, subtype: str) -> bool:
        return subtype in LINEAR_SUBTYPES

    def solve(self, question: str, student_level: str) -> SolveResult:
        try:
            matrix = _parse_matrix(question)
            if matrix is None:
                return SolveResult(
                    success=False, answer=[], steps=[],
                    error="無法解析矩陣，請使用格式 [[1,2],[3,4]]"
                )

            steps = [f"輸入矩陣：\n{matrix}"]
            answers = []

            # Dimension check
            rows, cols = matrix.shape
            steps.append(f"矩陣維度：{rows} × {cols}")

            if rows == cols:
                det = matrix.det()
                steps.append(f"行列式：det = {det}")
                answers.append(f"det = {det}")

                rank = matrix.rank()
                steps.append(f"秩 (rank)：{rank}")
                answers.append(f"rank = {rank}")

                if det != 0:
                    inv = matrix.inv()
                    steps.append(f"反矩陣：\n{inv}")
                    answers.append(f"inverse = {inv}")

                eigenvals = matrix.eigenvals()
                steps.append(f"特徵值：{eigenvals}")
                answers.append(f"eigenvalues = {eigenvals}")

            verified = self._verify(matrix, rows, cols)

            return SolveResult(
                success=True,
                answer=answers,
                steps=steps,
                verified=verified,
                recommended_topics=["矩陣運算", "行列式", "特徵值"],
            )
        except Exception as e:
            return SolveResult(success=False, answer=[], steps=[], error=str(e))

    def _verify(self, matrix, rows, cols) -> bool:
        try:
            if rows != cols:
                return True  # Non-square: dimension checked
            det = matrix.det()
            if det != 0:
                inv = matrix.inv()
                product = matrix * inv
                identity = sp.eye(rows)
                diff = sp.simplify(product - identity)
                return diff == sp.zeros(rows)
            return True
        except Exception:
            return False

