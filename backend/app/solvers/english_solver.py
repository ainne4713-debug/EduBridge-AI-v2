# -*- coding: utf-8 -*-
"""
English Solver: handles grammar, vocabulary, translation questions.
Uses rule-based analysis (no external API needed).
"""
import re
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class EnglishSolveResult:
    success: bool
    category: str
    subtype: str
    answer: List[str]
    explanation: List[str]
    grammar_points: List[str] = field(default_factory=list)
    vocabulary: List[str] = field(default_factory=list)
    recommended_topics: List[str] = field(default_factory=list)
    warning: Optional[str] = None


# Common grammar rules
TENSE_RULES = {
    "present simple": "主詞 + V(s/es)｜用於習慣、事實",
    "present continuous": "主詞 + am/is/are + Ving｜用於正在進行的動作",
    "past simple": "主詞 + V-ed / 不規則動詞｜用於過去完成的動作",
    "past continuous": "主詞 + was/were + Ving｜用於過去正在進行的動作",
    "present perfect": "主詞 + have/has + p.p.｜用於從過去持續到現在的動作",
    "future simple": "主詞 + will + V｜用於未來計劃或預測",
}

GRAMMAR_TIPS = {
    "passive": "被動語態：主詞 + be動詞 + 過去分詞 (p.p.)。例：The book was written by her.",
    "conditional": "假設語氣：If + 過去式, 主詞 + would + 原形動詞。例：If I were you, I would study harder.",
    "relative": "關係代名詞：who(人)、which(事物)、that(皆可)、whose(所有格)。",
    "gerund": "動名詞 (Ving) 當主詞或受詞：Swimming is fun. / I enjoy reading.",
    "infinitive": "不定詞 (to V)：I want to go. / It is important to study.",
}


class EnglishSolver:
    def solve(self, question: str, category: str, subtype: str) -> EnglishSolveResult:
        if category == "grammar":
            return self._solve_grammar(question, subtype)
        elif category == "vocabulary":
            return self._solve_vocabulary(question)
        elif category == "translation":
            return self._solve_translation(question)
        elif category == "reading_comprehension":
            return self._solve_reading(question)
        elif category == "writing":
            return self._solve_writing(question)
        else:
            return EnglishSolveResult(
                success=False, category=category, subtype=subtype,
                answer=[], explanation=[],
                warning="\u76ee\u524d\u5c1a\u672a\u652f\u63f4\u6b64\u985e\u578b\u82f1\u6587\u984c\u76ee",
                recommended_topics=["\u82f1\u6587\u57fa\u790e"],
            )

    def _solve_grammar(self, question: str, subtype: str) -> EnglishSolveResult:
        explanation = []
        grammar_points = []
        answer = []

        q_lower = question.lower()

        # Detect tense questions
        for tense, rule in TENSE_RULES.items():
            if tense.replace(" ", "") in q_lower.replace(" ", "") or tense in q_lower:
                grammar_points.append(rule)

        # Detect specific grammar patterns
        for key, tip in GRAMMAR_TIPS.items():
            if key in q_lower:
                grammar_points.append(tip)

        # Fill-in-blank detection
        blanks = re.findall(r"_{2,}|_+|\(\s*\)", question)
        if blanks:
            explanation.append("\u9019\u662f\u586b\u7a7a\u984c\uff0c\u9700\u8981\u6839\u64da\u4e0a\u4e0b\u6587\u548c\u6587\u6cd5\u898f\u5247\u9078\u64c7\u6b63\u78ba\u7b54\u6848\u3002")
            explanation.append("\u5206\u6790\u6b65\u9a5f\uff1a1. \u627e\u51fa\u4e3b\u8a5e 2. \u5224\u65b7\u6642\u614b 3. \u78ba\u8a8d\u4e3b\u8a5e\u52d5\u8a5e\u4e00\u81f4")

        if not grammar_points:
            explanation.append("\u8acb\u63d0\u4f9b\u5177\u9ad4\u7684\u6587\u6cd5\u984c\u76ee\uff0c\u4f8b\u5982\u300c\u9019\u53e5\u8a71\u7684\u6642\u614b\u662f\u4ec0\u9ebc\uff1f\u300d\u6216\u300c\u586b\u5165\u6b63\u78ba\u7684\u52d5\u8a5e\u5f62\u5f0f\u300d")
            grammar_points.append("\u5efa\u8b70\u8907\u7fd2\uff1a\u52d5\u8a5e\u6642\u614b\u3001\u4e3b\u8a5e\u52d5\u8a5e\u4e00\u81f4\u3001\u53e5\u578b\u7d50\u69cb")

        return EnglishSolveResult(
            success=True, category="grammar", subtype=subtype,
            answer=answer if answer else ["\u8acb\u63d0\u4f9b\u5177\u9ad4\u9078\u9805\u6216\u53e5\u5b50"],
            explanation=explanation + grammar_points,
            grammar_points=grammar_points,
            recommended_topics=["\u82f1\u6587\u6587\u6cd5", "\u52d5\u8a5e\u6642\u614b", "\u53e5\u578b\u7d50\u69cb"],
        )

    def _solve_vocabulary(self, question: str) -> EnglishSolveResult:
        # Extract English words from question
        words = re.findall(r"\b[a-zA-Z]{3,}\b", question)
        explanation = []

        if words:
            explanation.append(f"\u984c\u76ee\u4e2d\u7684\u82f1\u6587\u55ae\u5b57\uff1a{', '.join(words[:5])}")
            explanation.append("\u5efa\u8b70\u5b78\u7fd2\u65b9\u6cd5\uff1a")
            explanation.append("1. \u67e5\u95b1\u82f1\u82f1\u5b57\u5178\u4e86\u89e3\u539f\u59cb\u5b9a\u7fa9")
            explanation.append("2. \u5c0b\u627e\u4f8b\u53e5\u7406\u89e3\u7528\u6cd5")
            explanation.append("3. \u8a3b\u610f\u8a5e\u6027\uff08\u540d\u8a5e/\u52d5\u8a5e/\u5f62\u5bb9\u8a5e\uff09")
            explanation.append("4. \u5b78\u7fd2\u540c\u7fa9\u8a5e\u8207\u53cd\u7fa9\u8a5e")

        return EnglishSolveResult(
            success=True, category="vocabulary", subtype="word_meaning",
            answer=["\u8acb\u53c3\u8003\u4ee5\u4e0b\u89e3\u6790"],
            explanation=explanation or ["\u8acb\u63d0\u4f9b\u60f3\u67e5\u8a62\u7684\u82f1\u6587\u55ae\u5b57"],
            vocabulary=words[:5],
            recommended_topics=["\u82f1\u6587\u5b57\u5f59", "\u55ae\u5b57\u8a18\u61b6\u6cd5"],
        )

    def _solve_translation(self, question: str) -> EnglishSolveResult:
        explanation = [
            "\u7ffb\u8b6f\u6b65\u9a5f\uff1a",
            "1. \u627e\u51fa\u53e5\u5b50\u7684\u4e3b\u8a5e\u3001\u52d5\u8a5e\u3001\u53d7\u8a5e",
            "2. \u5224\u65b7\u6642\u614b\uff08\u904e\u53bb/\u73fe\u5728/\u672a\u4f86\uff09",
            "3. \u9010\u6b65\u7ffb\u8b6f\u6bcf\u500b\u8a5e\u7d44",
            "4. \u8abf\u6574\u8a9e\u5e8f\u7b26\u5408\u76ee\u6a19\u8a9e\u8a00\u7fd2\u6163",
            "5. \u6aa2\u67e5\u6587\u6cd5\u8207\u81ea\u7136\u5ea6",
        ]

        # Check if Chinese to English or English to Chinese
        has_chinese = bool(re.search(r"[\u4e00-\u9fff]", question))
        has_english = bool(re.search(r"[a-zA-Z]{3,}", question))

        if has_chinese and has_english:
            explanation.insert(0, "\u5075\u6e2c\u5230\u4e2d\u82f1\u6df7\u5408\u8a9e\u53e5\uff0c\u53ef\u80fd\u662f\u7ffb\u8b6f\u984c\u3002")

        return EnglishSolveResult(
            success=True, category="translation", subtype="translation",
            answer=["\u8acb\u53c3\u8003\u4ee5\u4e0b\u7ffb\u8b6f\u6b65\u9a5f"],
            explanation=explanation,
            recommended_topics=["\u4e2d\u82f1\u7ffb\u8b6f", "\u53e5\u578b\u7d50\u69cb", "\u6642\u614b\u4e00\u81f4"],
        )

    def _solve_reading(self, question: str) -> EnglishSolveResult:
        explanation = [
            "\u95b1\u8b80\u7406\u89e3\u7b56\u7565\uff1a",
            "1. \u5148\u770b\u984c\u76ee\uff0c\u4e86\u89e3\u8981\u627e\u4ec0\u9ebc",
            "2. \u5feb\u901f\u700f\u89bd\u6587\u7ae0\u627e\u51fa\u4e3b\u65e8 (main idea)",
            "3. \u91dd\u5c0d\u984c\u76ee\u5b9a\u4f4d\u95dc\u9375\u53e5",
            "4. \u6ce8\u610f\u8f49\u6298\u8a5e (however, but, although)",
            "5. \u63a8\u8ad6\u984c\u8981\u5f9e\u6587\u7ae0\u4e2d\u627e\u8b49\u64da",
        ]
        return EnglishSolveResult(
            success=True, category="reading_comprehension", subtype="passage_analysis",
            answer=["\u8acb\u53c3\u8003\u4ee5\u4e0b\u95b1\u8b80\u7b56\u7565"],
            explanation=explanation,
            recommended_topics=["\u82f1\u6587\u95b1\u8b80", "\u6587\u7ae0\u7d50\u69cb", "\u63a8\u8ad6\u6280\u5de7"],
        )

    def _solve_writing(self, question: str) -> EnglishSolveResult:
        explanation = [
            "\u82f1\u6587\u5beb\u4f5c\u67b6\u69cb\uff1a",
            "1. Introduction: \u958b\u982d\u5305\u542b\u4e3b\u984c\u53e5 (thesis statement)",
            "2. Body: 2-3 \u500b\u6bb5\u843d\uff0c\u6bcf\u6bb5\u4e00\u500b\u4e3b\u8981\u8ad6\u9ede + \u652f\u6301\u7d30\u7bc0",
            "3. Conclusion: \u7e3d\u7d50\u91cd\u9ede\uff0c\u4e0d\u52a0\u65b0\u8cc7\u8a0a",
            "",
            "\u5beb\u4f5c\u6280\u5de7\uff1a",
            "- \u4f7f\u7528\u9023\u63a5\u8a5e (However, Therefore, In addition)",
            "- \u907f\u514d\u91cd\u8907\u7528\u5b57\uff0c\u4f7f\u7528\u540c\u7fa9\u8a5e\u66ff\u63db",
            "- \u6bcf\u53e5\u8a71\u4e0d\u8981\u592a\u9577\uff0c15-20 \u5b57\u70ba\u4f73",
        ]
        return EnglishSolveResult(
            success=True, category="writing", subtype="essay_writing",
            answer=["\u8acb\u53c3\u8003\u4ee5\u4e0b\u5beb\u4f5c\u67b6\u69cb"],
            explanation=explanation,
            recommended_topics=["\u82f1\u6587\u5beb\u4f5c", "\u6bb5\u843d\u7d50\u69cb", "\u9023\u63a5\u8a5e"],
        )


english_solver = EnglishSolver()
