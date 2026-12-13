# -*- coding: utf-8 -*-
from app.classifiers.math_classifier import math_classifier
from app.solvers.solver_router import solver_router
from app.schemas.math_schemas import ClassifyResponse, SolveResponse, SolveRequest


class MathService:
    def classify(self, question: str) -> ClassifyResponse:
        result = math_classifier.classify(question)
        return ClassifyResponse(
            subject=result.subject,
            category=result.category,
            subtype=result.subtype,
            confidence=result.confidence,
        )

    def solve(self, request: SolveRequest) -> SolveResponse:
        classification = math_classifier.classify(request.question)

        # Determine status
        is_unknown = classification.category == "unknown"

        solve_result = solver_router.route(
            question=request.question,
            category=classification.category,
            subtype=classification.subtype,
            student_level=request.student_level,
        )

        if is_unknown or not solve_result.success:
            status = "unsupported" if is_unknown else ("unsupported" if not solve_result.success else "supported")
            return SolveResponse(
                category=classification.category,
                subtype=classification.subtype,
                answer=[],
                steps=solve_result.steps or [],
                verified=False,
                status=status,
                warning=solve_result.warning or solve_result.error or "\u6c42\u89e3\u5931\u6557",
                recommended_topics=solve_result.recommended_topics or [],
            )

        return SolveResponse(
            category=classification.category,
            subtype=classification.subtype,
            answer=solve_result.answer,
            steps=solve_result.steps,
            verified=solve_result.verified,
            status="supported",
            warning=solve_result.warning,
            recommended_topics=solve_result.recommended_topics,
        )


math_service = MathService()

