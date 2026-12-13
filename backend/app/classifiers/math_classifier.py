# -*- coding: utf-8 -*-
"""
Rule-based math classifier.
Architecture allows swapping to ML model in future.
All Chinese keywords are expressed as Unicode escapes to avoid
Windows cp950 encoding issues when loaded by uvicorn workers.
"""
import re
from dataclasses import dataclass

# Chinese keywords as Unicode escapes (safe on all platforms)
_ji_fen   = "\u7a4d\u5206"   # 積分
_wei_fen  = "\u5fae\u5206"   # 微分
_dao_shu  = "\u5c0e\u6578"   # 導數
_dao_han  = "\u5c0e\u51fd\u6578"  # 導函數
_qiu_dao  = "\u6c42\u5c0e"   # 求導
_ji_xian  = "\u6975\u9650"   # 極限
_qu_jin   = "\u8da8\u8fd1"   # 趨近
_wu_qiong = "\u7121\u7aae"   # 無窮
_wei_fen_eq = "\u5fae\u5206\u65b9\u7a0b"  # 微分方程
_ju_zhen  = "\u77e9\u9663"   # 矩陣
_hang_lie = "\u884c\u5217\u5f0f"  # 行列式
_te_zheng = "\u7279\u5fb5\u5024"  # 特徵值
_xiang_liang = "\u5411\u91cf\u7a7a\u9593"  # 向量空間
_zhi     = "\u79e9"           # 秩
_xian_xing_eq = "\u7dda\u6027\u65b9\u7a0b\u7d44"  # 線性方程組
_er_ci   = "\u4e8c\u6b21\u65b9\u7a0b"  # 二次方程
_san_ci  = "\u4e09\u6b21\u65b9\u7a0b"  # 三次方程
_jie_fang = "\u89e3\u65b9\u7a0b"  # 解方程
_yin_shi = "\u56e0\u5f0f\u5206\u89e3"  # 因式分解
_dui_shu = "\u5c0d\u6578"    # 對數
_zi_ran  = "\u81ea\u7136\u5c0d\u6578"  # 自然對數
_zhi_shu = "\u6307\u6578"    # 指數
_zhi_shu_fn = "\u6307\u6578\u51fd\u6578"  # 指數函數
_ping_jun = "\u5e73\u5747\u6578"  # 平均數
_zhong_wei = "\u4e2d\u4f4d\u6578"  # 中位數
_zhong_shu = "\u773e\u6578"  # 眾數
_biao_zhun = "\u6a19\u6e96\u5dee"  # 標準差
_bian_yi  = "\u8b8a\u7570\u6578"   # 變異數
_ji_lv   = "\u6a5f\u7387"    # 機率
_tong_ji = "\u7d71\u8a08"    # 統計
_pai_lie = "\u6392\u5217"    # 排列
_zu_he   = "\u7d44\u5408"    # 組合
_san_jiao = "\u4e09\u89d2\u5f62"  # 三角形
_yuan    = "\u5706"           # 圓
_mian_ji = "\u9762\u7a4d"    # 面積
_zhou_chang = "\u5468\u9577"  # 周長
_ti_ji   = "\u9ad4\u7a4d"    # 體積
_bi_shi  = "\u7562\u6c0f\u5b9a\u7406"  # 畢氏定理
_san_jiao_fn = "\u4e09\u89d2\u51fd\u6578"  # 三角函數
_zheng_xian = "\u6b63\u5f26"  # 正弦
_yi_ci   = "\u4e00\u6b21\u65b9\u7a0b"  # 一次方程
_jia    = "\u52a0"            # 加
_jian   = "\u6e1b"            # 減
_cheng  = "\u4e58"            # 乘
_chu    = "\u9664"            # 除
_fen_shu = "\u5206\u6578"    # 分數
_xiao_shu = "\u5c0f\u6578"   # 小數
_bai_fen = "\u767e\u5206\u6bd4"  # 百分比
_bu_ding = "\u4e0d\u5b9a\u7a4d\u5206"  # 不定積分
_ding_ji = "\u5b9a\u7a4d\u5206"  # 定積分
_mian_xian = "\u9762\u7a4d.*\u66f2\u7dda"  # 面積.*曲線
_xian_mian = "\u66f2\u7dda.*\u9762\u7a4d"  # 曲線.*面積
_dui_wei_fen = "\u5c0d.*\u5fae\u5206"  # 對.*微分
_ping_fang = "\u5e73\u65b9.*\u7b49\u65bc"  # 平方.*等於
_yin_fang = "\u56e0\u5f0f\u5206\u89e3.*\u65b9\u7a0b"  # 因式分解.*方程
_gao_si  = "\u9ad8\u65af\u6d88\u53bb"  # 高斯消去
_ke_suan = "\u6c42\u89e3.*x\\s*="  # 求解.*x =
_x_fang  = "x\\s*=.*\u65b9\u7a0b"  # x = .*方程


@dataclass
class ClassificationResult:
    subject: str
    category: str
    subtype: str
    confidence: float


# Keyword rules: (pattern_list, category, subtype, base_confidence)
_RULES = [
    # ── Calculus: Integral ───────────────────────────────────────────────────
    (
        [_ji_fen, r"integral", r"\u222b", r"\bintegrate\b",
         _bu_ding, _ding_ji, _mian_xian, _xian_mian],
        "calculus", "integral", 0.92,
    ),
    # ── Calculus: Derivative ─────────────────────────────────────────────────
    (
        [_wei_fen, _dao_shu, _dao_han, r"derivative", r"d/dx",
         r"f'\(", r"f''\(", _qiu_dao, _dui_wei_fen],
        "calculus", "derivative", 0.92,
    ),
    # ── Calculus: Limit ──────────────────────────────────────────────────────
    (
        [_ji_xian, r"limit", r"lim\b", _qu_jin, _wu_qiong],
        "calculus", "limit", 0.88,
    ),
    # ── Differential Equations ───────────────────────────────────────────────
    (
        [_wei_fen_eq, r"differential equation", r"\bODE\b", r"\bPDE\b",
         r"dy/dx\s*=", r"y''\s*[+\-]", r"y'\s*[+\-].*y\b"],
        "differential_equation", "ode", 0.93,
    ),
    # ── Linear Algebra: Matrix ───────────────────────────────────────────────
    (
        [_ju_zhen, r"matrix", _hang_lie, r"determinant", r"det\(",
         _xiang_liang, r"eigenvalue", _te_zheng, r"\brank\b", _zhi],
        "linear_algebra", "matrix", 0.91,
    ),
    # ── Linear Algebra: System ───────────────────────────────────────────────
    (
        [_xian_xing_eq, r"system of equations", _gao_si, r"Gaussian"],
        "linear_algebra", "linear_system", 0.88,
    ),
    # ── Algebra: Quadratic ───────────────────────────────────────────────────
    (
        [r"x\^2", r"x\*\*2", r"x\u00b2",
         _er_ci, r"quadratic", r"ax\^2", _ping_fang, _yin_fang],
        "algebra", "quadratic_equation", 0.90,
    ),
    # ── Algebra: Polynomial ──────────────────────────────────────────────────
    (
        [r"x\^[3-9]", r"x\*\*[3-9]", _san_ci, r"cubic"],
        "algebra", "polynomial_equation", 0.87,
    ),
    # ── Algebra: Linear Equation ─────────────────────────────────────────────
    (
        [_jie_fang, _ke_suan, r"solve.*x", _x_fang, _yi_ci,
         r"linear equation",
         r"\b\d+\s*[\*\xd7]?\s*x\s*[\+\-]",
         r"[\+\-\s]\s*x\s*=\s*\d"],
        "algebra", "linear_equation", 0.85,
    ),
    # ── Algebra: Factoring ───────────────────────────────────────────────────
    (
        [_yin_shi, r"factori[sz]e", r"factor out"],
        "algebra", "factoring", 0.88,
    ),
    # ── Algebra: Logarithm ───────────────────────────────────────────────────
    (
        [_dui_shu, r"logarithm", r"\blog\b", r"\bln\b", _zi_ran],
        "algebra", "logarithm", 0.87,
    ),
    # ── Algebra: Exponential ─────────────────────────────────────────────────
    (
        [_zhi_shu, r"exponent", r"e\^", r"2\^n", _zhi_shu_fn],
        "algebra", "exponential", 0.85,
    ),
    # ── Statistics ───────────────────────────────────────────────────────────
    (
        [_ping_jun, r"mean\b", _zhong_wei, r"median\b", _zhong_shu, r"mode\b",
         _biao_zhun, r"standard deviation", _bian_yi, r"variance",
         _ji_lv, r"probability", _tong_ji],
        "statistics", "descriptive_statistics", 0.88,
    ),
    (
        [_pai_lie, r"permutation", r"P\(\d", _zu_he, r"combination", r"C\(\d",
         r"\bP_\d", r"\bC_\d"],
        "statistics", "combinatorics", 0.87,
    ),
    # ── Geometry ─────────────────────────────────────────────────────────────
    (
        [_san_jiao, r"triangle", _yuan, r"circle", _mian_ji, r"area",
         _zhou_chang, r"perimeter", _ti_ji, r"volume", _bi_shi, r"Pythagorean"],
        "geometry", "plane_geometry", 0.86,
    ),
    (
        [r"\bsin\b", r"\bcos\b", r"\btan\b", r"\bcot\b", r"\bsec\b", r"\bcsc\b",
         _san_jiao_fn, r"trigonometric", _zheng_xian, r"cosine", r"sine"],
        "geometry", "trigonometry", 0.89,
    ),
    # ── Arithmetic ───────────────────────────────────────────────────────────
    (
        [r"^\s*[\d\s\+\-\*/\(\)\.]+\s*[=?？]",
         r"compute\s+[\d\+\-\*/]+",
         _jia, _jian, _cheng, _chu, _fen_shu, _xiao_shu, _bai_fen, r"percent"],
        "arithmetic", "basic_arithmetic", 0.82,
    ),
    # ── Engineering Mathematics ──────────────────────────────────────────────
    (
        ["\u5085\u7acb\u8449", "\u5085\u91cc\u53f6",
         "\u5085\u7acb\u8449\u7d1a\u6578", "\u5085\u7acb\u8449\u8f49\u63db",
         "\u53cd\u5085\u7acb\u8449",
         r"\bFourier\b", r"Fourier series", r"Fourier transform",
         r"inverse Fourier"],
        "engineering_mathematics", "fourier_transform", 0.93,
    ),
    (
        ["\u62c9\u666e\u62c9\u65af", "\u53cd\u62c9\u666e\u62c9\u65af",
         r"\bLaplace\b", r"Laplace transform", r"inverse Laplace"],
        "engineering_mathematics", "laplace_transform", 0.93,
    ),
    (
        [r"\bZ[\s-]?transform", "Z\u8f49\u63db", "Z \u8f49\u63db",
         r"\bz-transform\b"],
        "engineering_mathematics", "z_transform", 0.91,
    ),
]


class MathClassifier:
    """Rule-based classifier. Interface designed for future ML replacement."""

    def classify(self, question: str) -> ClassificationResult:
        text = question.strip()
        best: tuple | None = None
        best_conf = 0.0

        for patterns, category, subtype, base_conf in _RULES:
            matches = sum(1 for p in patterns if re.search(p, text, re.IGNORECASE))
            if matches > 0:
                conf = min(base_conf + 0.02 * (matches - 1), 0.99)
                if conf > best_conf:
                    best_conf = conf
                    best = (category, subtype, conf)

        if best is None:
            return ClassificationResult(
                subject="mathematics",
                category="unknown",
                subtype="unknown",
                confidence=0.0,
            )

        return ClassificationResult(
            subject="mathematics",
            category=best[0],
            subtype=best[1],
            confidence=round(best[2], 3),
        )


math_classifier = MathClassifier()
