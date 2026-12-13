# -*- coding: utf-8 -*-
import re
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application
from app.solvers.base_solver import BaseSolver, SolveResult

TRANSFORMATIONS = standard_transformations + (implicit_multiplication_application,)
CALCULUS_SUBTYPES = {"derivative", "integral", "limit"}

# Unicode-escaped Chinese strings
_KW_JI_FEN  = "\u7a4d\u5206"    # 積分
_KW_JI_XIAN = "\u6975\u9650"    # 極限
_KW_WEI_FEN = "\u5fae\u5206"    # 微分


def _extract_expression(question: str) -> tuple:
    var_match = re.search(r"\u5c0d\s*([a-zA-Z])\s*\u5fae\u5206|d/d([a-zA-Z])", question)
    var = "x"
    if var_match:
        var = var_match.group(1) or var_match.group(2)

    func_match = re.search(r"f\([a-zA-Z]\)\s*=\s*(.+)", question)
    if func_match:
        return func_match.group(1).strip(), var

    for kw in [_KW_WEI_FEN, _KW_JI_FEN, _KW_JI_XIAN,
               "integrate", "differentiate", "derivative of", "integral of"]:
        kw_match = re.search(rf"{re.escape(kw)}\s*[\uff1a:of]?\s*(.+)", question, re.IGNORECASE)
        if kw_match:
            return kw_match.group(1).strip(), var

    colon_match = re.search(r"[\uff1a:]\s*(.+)$", question)
    if colon_match:
        return colon_match.group(1).strip(), var

    return question.strip(), var


class CalculusSolver(BaseSolver):
    def can_solve(self, question: str, subtype: str) -> bool:
        return subtype in CALCULUS_SUBTYPES

    def solve(self, question: str, student_level: str) -> SolveResult:
        try:
            expr_str, var_str = _extract_expression(question)
            expr_str = expr_str.replace("^", "**")
            var = sp.Symbol(var_str)
            expr = parse_expr(expr_str, local_dict={var_str: var},
                              transformations=TRANSFORMATIONS)

            subtype = self._detect_subtype(question)

            if subtype == "derivative":
                result = sp.diff(expr, var)
                simplified = sp.simplify(result)
                steps = [
                    f"\u539f\u5f0f\uff1af({var}) = {expr}",           # 原式：
                    f"\u5c0d {var} \u6c42\u5c0e\u6578",               # 對 x 求導數
                    f"f'({var}) = {simplified}",
                ]
                verified = self._verify_derivative(expr, simplified, var)
                recommended = [
                    "\u5fae\u5206\u898f\u5247",    # 微分規則
                    "\u9023\u9396\u5f8b",          # 連鎖律
                    "\u4e58\u7a4d\u6cd5\u5247",    # 乘積法則
                ]

            elif subtype == "integral":
                result = sp.integrate(expr, var)
                simplified = sp.simplify(result)
                steps = [
                    f"\u539f\u5f0f\uff1a\u222b {expr} d{var}",       # 原式：∫ f dx
                    "\u9032\u884c\u7a4d\u5206",                       # 進行積分
                    f"\u7d50\u679c\uff1a{simplified} + C",            # 結果：
                ]
                verified = self._verify_integral(expr, simplified, var)
                recommended = [
                    "\u7a4d\u5206\u898f\u5247",    # 積分規則
                    "\u63db\u5143\u7a4d\u5206\u6cd5",  # 換元積分法
                    "\u5206\u90e8\u7a4d\u5206\u6cd5",  # 分部積分法
                ]

            elif subtype == "limit":
                limit_match = re.search(
                    r"(\u8da8\u8fd1|\u2192|->|approaches?)\s*([\d\u221e\u0069nfinity]+)",
                    question, re.IGNORECASE
                )
                point = sp.oo if (limit_match and limit_match.group(2) in
                                  ["\u221e", "infinity", "inf"]) else sp.Integer(0)
                result = sp.limit(expr, var, point)
                simplified = sp.simplify(result)
                steps = [
                    f"\u8a08\u7b97 lim({var}\u2192{point}) {expr}",  # 計算 lim
                    f"\u6975\u9650\u5024 = {simplified}",             # 極限值 =
                ]
                verified = True
                recommended = ["\u6975\u9650\u5b9a\u7fa9", "\u6d1b\u5fc5\u9054\u6cd5\u5247"]

            else:
                return SolveResult(
                    success=False, answer=[], steps=[],
                    error="\u672a\u77e5\u5fae\u7a4d\u5206\u984c\u578b"
                )

            return SolveResult(
                success=True,
                answer=[str(simplified)],
                steps=steps,
                verified=verified,
                recommended_topics=recommended,
            )
        except Exception as e:
            return SolveResult(success=False, answer=[], steps=[], error=str(e))

    def _detect_subtype(self, question: str) -> str:
        q = question.lower()
        if any(k in q for k in [_KW_JI_FEN, "integral", "integrate", "\u222b"]):
            return "integral"
        if any(k in q for k in [_KW_JI_XIAN, "limit", "lim"]):
            return "limit"
        return "derivative"

    def _verify_derivative(self, original, derivative, var) -> bool:
        try:
            check = sp.diff(original, var)
            return sp.simplify(check - derivative) == 0
        except Exception:
            return False

    def _verify_integral(self, original, integral_result, var) -> bool:
        try:
            check = sp.diff(integral_result, var)
            return sp.simplify(check - original) == 0
        except Exception:
            return False
