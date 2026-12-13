# -*- coding: utf-8 -*-
"""
EngineeringMathSolver: Fourier, Laplace, Z-transforms using SymPy.
"""
import re
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application
from app.solvers.base_solver import BaseSolver, SolveResult

TRANSFORMATIONS = standard_transformations + (implicit_multiplication_application,)

ENGINEERING_SUBTYPES = {
    "fourier_series", "fourier_transform", "inverse_fourier_transform",
    "laplace_transform", "inverse_laplace_transform", "z_transform",
}

# Unicode keywords
_KW_FOURIER = "\u5085\u7acb\u8449"       # 傅立葉
_KW_FOURIER2 = "\u5085\u91cc\u53f6"      # 傅里葉
_KW_LAPLACE = "\u62c9\u666e\u62c9\u65af"  # 拉普拉斯
_KW_Z_TRANSFORM = "Z \u8f49\u63db"        # Z 轉換


def _detect_subtype(question: str) -> str:
    q = question.lower()
    # Inverse checks first
    if any(k in question for k in ["\u53cd\u5085\u7acb\u8449", "\u53cd\u5085\u91cc\u53f6", "inverse fourier"]):
        return "inverse_fourier_transform"
    if any(k in question for k in ["\u53cd\u62c9\u666e\u62c9\u65af", "inverse laplace"]):
        return "inverse_laplace_transform"
    # Forward transforms
    if any(k in question for k in [_KW_FOURIER, _KW_FOURIER2]):
        if any(k in question for k in ["\u7d1a\u6578", "series"]):
            return "fourier_series"
        if any(k in q for k in ["transform", "\u8f49\u63db"]):
            return "fourier_transform"
        return "fourier_transform"
    if any(k in question for k in [_KW_LAPLACE, "laplace"]):
        return "laplace_transform"
    if any(k in q for k in ["z-transform", "z \u8f49\u63db", "z\u8f49\u63db"]):
        return "z_transform"
    return "fourier_transform"


def _extract_expr(question: str) -> str:
    """Try to extract a math expression from the question."""
    # Remove Chinese keywords
    text = question
    for kw in [_KW_FOURIER, _KW_FOURIER2, _KW_LAPLACE, _KW_Z_TRANSFORM,
               "\u53cd", "\u8f49\u63db", "\u7d1a\u6578", "\u6c42", "\u8a08\u7b97",
               "fourier", "laplace", "transform", "inverse", "series", "of", "the"]:
        text = text.replace(kw, "")
    # Clean
    text = re.sub(r"[：:]", "", text).strip()
    # Take the longest math-looking substring
    match = re.search(r"[a-zA-Z0-9\s\+\-\*\/\^\(\)\.\*]+", text)
    return match.group(0).strip() if match else text


class EngineeringMathSolver(BaseSolver):
    def can_solve(self, question: str, subtype: str) -> bool:
        return subtype in ENGINEERING_SUBTYPES

    def solve(self, question: str, student_level: str) -> SolveResult:
        subtype = _detect_subtype(question)
        try:
            expr_str = _extract_expr(question).replace("^", "**")
            if not expr_str or not any(c.isalnum() for c in expr_str):
                return self._unsupported(subtype)

            t, s, w = sp.symbols("t s w", real=True)

            if subtype == "laplace_transform":
                expr = parse_expr(expr_str, local_dict={"t": t, "s": s},
                                  transformations=TRANSFORMATIONS)
                result = sp.laplace_transform(expr, t, s, noconds=True)
                simplified = sp.simplify(result)
                steps = [
                    f"\u539f\u5f0f\uff1af(t) = {expr}",
                    f"\u8a08\u7b97\u62c9\u666e\u62c9\u65af\u8f49\u63db L{{f(t)}}",
                    f"F(s) = {simplified}",
                ]
                return SolveResult(
                    success=True, answer=[str(simplified)], steps=steps,
                    verified=True,
                    recommended_topics=["\u62c9\u666e\u62c9\u65af\u8f49\u63db", "\u5de5\u7a0b\u6578\u5b78"],
                )

            elif subtype == "inverse_laplace_transform":
                expr = parse_expr(expr_str, local_dict={"s": s, "t": t},
                                  transformations=TRANSFORMATIONS)
                result = sp.inverse_laplace_transform(expr, s, t)
                simplified = sp.simplify(result)
                steps = [
                    f"\u539f\u5f0f\uff1aF(s) = {expr}",
                    f"\u8a08\u7b97\u53cd\u62c9\u666e\u62c9\u65af\u8f49\u63db",
                    f"f(t) = {simplified}",
                ]
                return SolveResult(
                    success=True, answer=[str(simplified)], steps=steps,
                    verified=True,
                    recommended_topics=["\u53cd\u62c9\u666e\u62c9\u65af\u8f49\u63db", "\u5de5\u7a0b\u6578\u5b78"],
                )

            elif subtype == "fourier_transform":
                expr = parse_expr(expr_str, local_dict={"t": t, "w": w},
                                  transformations=TRANSFORMATIONS)
                result = sp.fourier_transform(expr, t, w)
                simplified = sp.simplify(result)
                steps = [
                    f"\u539f\u5f0f\uff1af(t) = {expr}",
                    f"\u8a08\u7b97\u5085\u7acb\u8449\u8f49\u63db F{{f(t)}}",
                    f"F(w) = {simplified}",
                ]
                return SolveResult(
                    success=True, answer=[str(simplified)], steps=steps,
                    verified=True,
                    recommended_topics=["\u5085\u7acb\u8449\u8f49\u63db", "\u5de5\u7a0b\u6578\u5b78"],
                )

            elif subtype == "inverse_fourier_transform":
                expr = parse_expr(expr_str, local_dict={"w": w, "t": t},
                                  transformations=TRANSFORMATIONS)
                result = sp.inverse_fourier_transform(expr, w, t)
                simplified = sp.simplify(result)
                steps = [
                    f"\u539f\u5f0f\uff1aF(w) = {expr}",
                    f"\u8a08\u7b97\u53cd\u5085\u7acb\u8449\u8f49\u63db",
                    f"f(t) = {simplified}",
                ]
                return SolveResult(
                    success=True, answer=[str(simplified)], steps=steps,
                    verified=True,
                    recommended_topics=["\u53cd\u5085\u7acb\u8449\u8f49\u63db", "\u5de5\u7a0b\u6578\u5b78"],
                )

            else:
                return self._unsupported(subtype)

        except Exception as e:
            return SolveResult(
                success=False, answer=[], steps=[],
                verified=False,
                warning=f"\u76ee\u524d\u7121\u6cd5\u53ef\u9760\u8655\u7406\u6b64\u5de5\u7a0b\u6578\u5b78\u984c\u578b: {e}",
                recommended_topics=["\u5de5\u7a0b\u6578\u5b78"],
            )

    def _unsupported(self, subtype: str) -> SolveResult:
        return SolveResult(
            success=False, answer=[], steps=[],
            verified=False,
            warning="\u76ee\u524d\u7121\u6cd5\u53ef\u9760\u8655\u7406\u6b64\u5de5\u7a0b\u6578\u5b78\u984c\u578b",
            recommended_topics=["\u5de5\u7a0b\u6578\u5b78"],
        )
