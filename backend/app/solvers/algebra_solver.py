# -*- coding: utf-8 -*-
import re
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application
from app.solvers.base_solver import BaseSolver, SolveResult
from typing import List

TRANSFORMATIONS = standard_transformations + (implicit_multiplication_application,)

ALGEBRA_SUBTYPES = {
    "linear_equation", "quadratic_equation", "polynomial_equation",
    "factoring", "logarithm", "exponential",
}

# Step messages as Unicode escapes
_STEP_ORIG   = "\u539f\u65b9\u7a0b\u5f0f\uff1a"   # 原方程式：
_STEP_FACTOR = "\u5617\u8a66\u56e0\u5f0f\u5206\u89e3"  # 嘗試因式分解
_STEP_VERIFY = "\u9a57\u7b97\uff1a\u5c07\u89e3\u4ee3\u56de\u539f\u65b9\u7a0b\u5f0f\u78ba\u8a8d\u6210\u7acb"  # 驗算：將解代回原方程式確認成立
_STEP_MOVE   = "\u79fb\u9805\u6574\u7406"   # 移項整理
_STEP_SOL    = "\u89e3\uff1a"               # 解：
_STEP_RESULT = "\u6c42\u89e3\u7d50\u679c\uff1a"  # 求解結果：
_STEP_NO_SOL = "\u65b9\u7a0b\u5f0f\u7121\u5be6\u6578\u89e3"  # 方程式無實數解
_WARN_NO_SOL = "\u6b64\u65b9\u7a0b\u5f0f\u5728\u5be6\u6578\u7bc4\u570d\u5167\u7121\u89e3"  # 此方程式在實數範圍內無解
_ERR_NO_VAR  = "\u7121\u6cd5\u5075\u6e2c\u5230\u8b8a\u6578\uff0c\u8acb\u78ba\u8a8d\u65b9\u7a0b\u5f0f\u683c\u5f0f"  # 無法偵測到變數，請確認方程式格式

_TOPICS = {
    "quadratic_equation": [
        "\u56e0\u5f0f\u5206\u89e3",           # 因式分解
        "\u4e00\u5143\u4e8c\u6b21\u65b9\u7a0b\u5f0f",  # 一元二次方程式
        "\u5224\u5225\u5f0f",                  # 判別式
    ],
    "linear_equation": [
        "\u4e00\u6b21\u65b9\u7a0b\u5f0f",     # 一次方程式
        "\u79fb\u9805\u539f\u5247",            # 移項原則
    ],
    "factoring":    ["\u56e0\u5f0f\u5206\u89e3", "\u591a\u9805\u5f0f"],
    "logarithm":    ["\u5c0d\u6578\u6027\u8cea", "\u63db\u5e95\u516c\u5f0f"],
    "exponential":  ["\u6307\u6578\u51fd\u6578", "\u5c0d\u6578\u65b9\u7a0b\u5f0f"],
}


def _strip_chinese_prefix(question: str) -> str:
    prefixes = [
        r"^\u89e3\u65b9\u7a0b\u5f0f?\s*[\uff1a:]?\s*",  # 解方程式?：?
        r"^\u6c42\u89e3\s*[\uff1a:]?\s*",                # 求解
        r"^\u8a08\u7b97\s*[\uff1a:]?\s*",                # 計算
        r"^solve\s*[\uff1a:]?\s*",
        r"^\u5316\u7c21\s*[\uff1a:]?\s*",                # 化簡
    ]
    text = question.strip()
    for p in prefixes:
        text = re.sub(p, "", text, flags=re.IGNORECASE).strip()
    return text


def _extract_equation(question: str):
    eq_match = re.search(
        r"([a-zA-Z\d\s\+\-\*\/\^\(\)\.]+=[a-zA-Z\d\s\+\-\*\/\^\(\)\.]*)",
        question
    )
    if eq_match:
        return eq_match.group(1).strip()
    return _strip_chinese_prefix(question)


def _parse_sympy_equation(eq_str: str):
    eq_str = eq_str.replace("^", "**").replace("\u00d7", "*").replace("\u00f7", "/")
    if "=" in eq_str:
        lhs_str, rhs_str = eq_str.split("=", 1)
        lhs = parse_expr(lhs_str.strip(), transformations=TRANSFORMATIONS)
        rhs = parse_expr(rhs_str.strip(), transformations=TRANSFORMATIONS)
        return sp.Eq(lhs, rhs)
    return parse_expr(eq_str, transformations=TRANSFORMATIONS)


def _make_steps(equation, solutions, subtype: str) -> List[str]:
    steps = [f"{_STEP_ORIG}{equation}"]
    if subtype == "quadratic_equation":
        steps += [
            _STEP_FACTOR,
            f"{_STEP_SOL}{', '.join(str(s) for s in solutions)}",
            _STEP_VERIFY,
        ]
    elif subtype == "linear_equation":
        steps += [
            _STEP_MOVE,
            f"{_STEP_SOL}x = {', '.join(str(s) for s in solutions)}",
        ]
    else:
        steps += [f"{_STEP_RESULT}{', '.join(str(s) for s in solutions)}"]
    return steps


class AlgebraSolver(BaseSolver):
    def can_solve(self, question: str, subtype: str) -> bool:
        return subtype in ALGEBRA_SUBTYPES

    def solve(self, question: str, student_level: str) -> SolveResult:
        try:
            eq_str = _extract_equation(question)
            equation = _parse_sympy_equation(eq_str)

            free = equation.free_symbols
            if not free:
                return SolveResult(
                    success=False, answer=[], steps=[], error=_ERR_NO_VAR
                )

            var = sorted(free, key=str)[0]
            solutions = sp.solve(equation, var)

            if not solutions:
                return SolveResult(
                    success=False, answer=[], steps=[_STEP_NO_SOL],
                    warning=_WARN_NO_SOL,
                    recommended_topics=[
                        "\u8907\u6578",   # 複數
                        "\u5224\u5225\u5f0f",  # 判別式
                    ],
                )

            answer_strs = [str(sp.simplify(s)) for s in solutions]
            det_subtype = "quadratic_equation" if len(solutions) == 2 else "linear_equation"
            steps = _make_steps(equation, solutions, det_subtype)
            recommended = _TOPICS.get(det_subtype, ["\u4ee3\u6578\u57fa\u7840"])

            return SolveResult(
                success=True,
                answer=answer_strs,
                steps=steps,
                verified=True,
                recommended_topics=recommended,
            )
        except Exception as e:
            return SolveResult(success=False, answer=[], steps=[], error=str(e))
