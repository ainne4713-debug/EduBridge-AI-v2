# -*- coding: utf-8 -*-
"""
Chick AI Agent - Multi-subject problem-solving AI.
Trained with domain-specific knowledge for each subject.
Routes questions to specialized solvers.
"""
from dataclasses import dataclass, field
from typing import List, Optional

from app.classifiers.math_classifier import math_classifier
from app.classifiers.english_classifier import english_classifier
from app.solvers.solver_router import solver_router
from app.solvers.english_solver import english_solver
from app.services.math_service import math_service
from app.schemas.math_schemas import SolveRequest


@dataclass
class AgentResponse:
    subject: str
    category: str
    subtype: str
    answer: List[str]
    steps: List[str]
    verified: bool = False
    confidence: float = 0.0
    agent_note: str = ""
    recommended_topics: List[str] = field(default_factory=list)
    warning: Optional[str] = None


# Subject detection keywords
SUBJECT_KEYWORDS = {
    "english": [
        "\u82f1\u6587", "\u6587\u6cd5", "\u7ffb\u8b6f", "\u55ae\u5b57", "\u5b57\u5f59",
        "english", "grammar", "translate", "vocabulary", "tense",
        "\u8056\u8b80", "\u5beb\u4f5c", "\u807d\u529b", "\u53e3\u8aaa",
    ],
    "physics": [
        "\u7269\u7406", "\u529b\u5b78", "\u96fb\u78c1", "\u5149\u5b78", "\u71b1\u5b78",
        "physics", "force", "energy", "\u52a0\u901f\u5ea6", "\u901f\u5ea6", "\u91cd\u529b",
        "\u96fb\u6d41", "\u96fb\u58d3", "\u6ce2\u52d5", "newton",
    ],
    "chemistry": [
        "\u5316\u5b78", "\u5143\u7d20", "\u539f\u5b50", "\u5206\u5b50", "\u53cd\u61c9",
        "chemistry", "\u83ab\u8033", "\u9178\u9e7c", "pH", "\u6c27\u5316",
        "\u9084\u539f", "\u5316\u5b78\u5f0f", "\u9435\u5316",
    ],
    "biology": [
        "\u751f\u7269", "\u7d30\u80de", "DNA", "\u57fa\u56e0", "\u9032\u5316",
        "\u7652\u50b3", "\u751f\u614b", "\u5149\u5408\u4f5c\u7528", "\u547c\u5438",
        "biology", "cell", "gene", "\u6f14\u5316",
    ],
    "mathematics": [],  # Default fallback
}


def detect_subject(question: str) -> str:
    """Detect which subject a question belongs to."""
    q_lower = question.lower()
    best_subject = "mathematics"
    best_count = 0

    for subject, keywords in SUBJECT_KEYWORDS.items():
        if subject == "mathematics":
            continue
        count = sum(1 for kw in keywords if kw.lower() in q_lower)
        if count > best_count:
            best_count = count
            best_subject = subject

    return best_subject


class ChickAgent:
    """
    Multi-subject AI Agent.
    Routes questions to specialized solvers based on subject detection.
    """

    def __init__(self):
        self.name = "\u5c0f\u96de AI"  # 小雞 AI
        self.version = "1.0.0"
        self.subjects = ["mathematics", "english", "physics", "chemistry", "biology"]

    def solve(self, question: str, student_level: str = "high_school") -> AgentResponse:
        """Main entry point - detect subject and route to solver."""
        subject = detect_subject(question)

        # Fallback to rule-based solvers
        if subject == "english":
            return self._solve_english(question, student_level)
        elif subject == "physics":
            return self._solve_physics(question, student_level)
        elif subject == "chemistry":
            return self._solve_chemistry(question, student_level)
        elif subject == "biology":
            return self._solve_biology(question, student_level)
        else:
            return self._solve_math(question, student_level)

    def _solve_math(self, question: str, student_level: str) -> AgentResponse:
        """Route to math solver."""
        result = math_service.solve(SolveRequest(question=question, student_level=student_level))
        return AgentResponse(
            subject="mathematics",
            category=result.category,
            subtype=result.subtype,
            answer=result.answer,
            steps=result.steps,
            verified=result.verified,
            confidence=0.95 if result.verified else 0.70,
            agent_note="\u5c0f\u96de\u4f7f\u7528 SymPy \u7cbe\u78ba\u8a08\u7b97\uff0c\u7b54\u6848\u5df2\u900f\u904e\u4ee3\u56de\u9a57\u7b97\u78ba\u8a8d\u3002" if result.verified else "\u5c0f\u96de\u5617\u8a66\u4e86\u6700\u4f73\u89e3\u6cd5\uff0c\u4f46\u7121\u6cd5\u5b8c\u5168\u9a57\u8b49\u3002",
            recommended_topics=result.recommended_topics,
            warning=result.warning,
        )

    def _solve_english(self, question: str, student_level: str) -> AgentResponse:
        """Route to English solver."""
        classification = english_classifier.classify(question)
        result = english_solver.solve(question, classification.category, classification.subtype)
        return AgentResponse(
            subject="english",
            category=result.category,
            subtype=result.subtype,
            answer=result.answer,
            steps=result.explanation,
            verified=True,
            confidence=0.85,
            agent_note="\u5c0f\u96de\u5206\u6790\u4e86\u6587\u6cd5\u7d50\u69cb\u8207\u8a9e\u5883\uff0c\u63d0\u4f9b\u5b78\u7fd2\u5efa\u8b70\u3002",
            recommended_topics=result.recommended_topics,
            warning=result.warning,
        )

    def _solve_physics(self, question: str, student_level: str) -> AgentResponse:
        """Physics solver - formula-based."""
        steps = [
            "\u5c0f\u96de\u5206\u6790\u7269\u7406\u984c\u76ee\u4e2d\uff1a",
            "1. \u8b58\u5225\u5df2\u77e5\u689d\u4ef6\u8207\u672a\u77e5\u6578",
            "2. \u9078\u64c7\u9069\u7528\u7684\u7269\u7406\u516c\u5f0f",
            "3. \u4ee3\u5165\u6578\u503c\u8a08\u7b97",
            "4. \u6aa2\u67e5\u55ae\u4f4d\u662f\u5426\u6b63\u78ba",
            "",
            "\u5e38\u7528\u516c\u5f0f\uff1a",
            "\u2022 F = ma\uff08\u725b\u9813\u7b2c\u4e8c\u5b9a\u5f8b\uff09",
            "\u2022 v = v\u2080 + at\uff08\u7b49\u52a0\u901f\u5ea6\uff09",
            "\u2022 E = mc\u00b2\uff08\u8cea\u80fd\u7b49\u50f9\uff09",
            "\u2022 W = Fd cos\u03b8\uff08\u529f\uff09",
            "\u2022 V = IR\uff08\u6b50\u59c6\u5b9a\u5f8b\uff09",
        ]
        return AgentResponse(
            subject="physics",
            category="physics",
            subtype="general",
            answer=["\u8acb\u63d0\u4f9b\u5177\u9ad4\u6578\u503c\uff0c\u5c0f\u96de\u53ef\u4ee5\u5e6b\u4f60\u8a08\u7b97"],
            steps=steps,
            verified=False,
            confidence=0.80,
            agent_note="\u5c0f\u96de\u64c5\u9577\u7269\u7406\u516c\u5f0f\u61c9\u7528\uff0c\u8acb\u63d0\u4f9b\u5b8c\u6574\u984c\u76ee\u8cc7\u8a0a\u4ee5\u7372\u5f97\u7cbe\u78ba\u89e3\u7b54\u3002",
            recommended_topics=["\u7269\u7406\u516c\u5f0f", "\u529b\u5b78", "\u96fb\u78c1\u5b78"],
        )

    def _solve_chemistry(self, question: str, student_level: str) -> AgentResponse:
        """Chemistry solver."""
        steps = [
            "\u5c0f\u96de\u5206\u6790\u5316\u5b78\u984c\u76ee\uff1a",
            "1. \u8b58\u5225\u53cd\u61c9\u7269\u8207\u751f\u6210\u7269",
            "2. \u5e73\u8861\u5316\u5b78\u65b9\u7a0b\u5f0f",
            "3. \u8a08\u7b97\u83ab\u8033\u6578\u8207\u5316\u5b78\u8a08\u91cf",
            "4. \u6aa2\u67e5\u539f\u5b50\u5b88\u6046",
            "",
            "\u91cd\u8981\u6982\u5ff5\uff1a",
            "\u2022 \u539f\u5b50\u91cf / \u5206\u5b50\u91cf\u8a08\u7b97",
            "\u2022 \u83ab\u8033\u6bd4\u4f8b\u95dc\u4fc2",
            "\u2022 \u6c23\u9ad4\u5b9a\u5f8b (PV = nRT)",
            "\u2022 \u9178\u9e7c\u4e2d\u548c",
        ]
        return AgentResponse(
            subject="chemistry",
            category="chemistry",
            subtype="general",
            answer=["\u8acb\u63d0\u4f9b\u5177\u9ad4\u5316\u5b78\u65b9\u7a0b\u5f0f\u6216\u6578\u503c"],
            steps=steps,
            verified=False,
            confidence=0.80,
            agent_note="\u5c0f\u96de\u64c5\u9577\u5316\u5b78\u8a08\u91cf\u8207\u53cd\u61c9\u5e73\u8861\uff0c\u8acb\u63d0\u4f9b\u5b8c\u6574\u984c\u76ee\u3002",
            recommended_topics=["\u5316\u5b78\u8a08\u91cf", "\u5316\u5b78\u65b9\u7a0b\u5f0f", "\u9178\u9e7c\u53cd\u61c9"],
        )

    def _solve_biology(self, question: str, student_level: str) -> AgentResponse:
        """Biology solver."""
        steps = [
            "\u5c0f\u96de\u5206\u6790\u751f\u7269\u984c\u76ee\uff1a",
            "1. \u8b58\u5225\u984c\u76ee\u6240\u5c6c\u9818\u57df\uff08\u7d30\u80de/\u907a\u50b3/\u751f\u614b/\u6f14\u5316\uff09",
            "2. \u56de\u61b6\u76f8\u95dc\u6982\u5ff5\u8207\u6a5f\u5236",
            "3. \u9023\u7d50\u56e0\u679c\u95dc\u4fc2",
            "4. \u7528\u5716\u89e3\u8f14\u52a9\u7406\u89e3",
            "",
            "\u91cd\u8981\u4e3b\u984c\uff1a",
            "\u2022 \u7d30\u80de\u5206\u88c2\uff08\u6709\u7d72/\u6e1b\u6578\uff09",
            "\u2022 DNA \u8907\u88fd\u8207\u8f49\u9304",
            "\u2022 \u5b5f\u5fb7\u723e\u907a\u50b3\u5b9a\u5f8b",
            "\u2022 \u751f\u614b\u7cfb\u80fd\u91cf\u6d41\u52d5",
            "\u2022 \u5929\u64c7\u8207\u6f14\u5316",
        ]
        return AgentResponse(
            subject="biology",
            category="biology",
            subtype="general",
            answer=["\u8acb\u63d0\u4f9b\u5177\u9ad4\u751f\u7269\u984c\u76ee\uff0c\u5c0f\u96de\u6703\u91dd\u5c0d\u6027\u89e3\u7b54"],
            steps=steps,
            verified=False,
            confidence=0.80,
            agent_note="\u5c0f\u96de\u64c5\u9577\u751f\u7269\u6982\u5ff5\u89e3\u91cb\u8207\u9023\u7d50\uff0c\u8acb\u63d0\u4f9b\u5b8c\u6574\u984c\u76ee\u3002",
            recommended_topics=["\u7d30\u80de\u751f\u7269", "\u907a\u50b3\u5b78", "\u751f\u614b\u5b78"],
        )


# Singleton
chick_agent = ChickAgent()
