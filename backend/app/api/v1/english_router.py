# -*- coding: utf-8 -*-
from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import List, Optional
from app.classifiers.english_classifier import english_classifier
from app.solvers.english_solver import english_solver

router = APIRouter(prefix="/english", tags=["English"])


class EnglishQuestion(BaseModel):
    question: str = Field(..., min_length=1)
    student_level: str = Field(default="high_school")


class EnglishClassifyResponse(BaseModel):
    subject: str
    category: str
    subtype: str
    confidence: float


class EnglishSolveResponse(BaseModel):
    category: str
    subtype: str
    answer: List[str]
    explanation: List[str]
    grammar_points: List[str]
    vocabulary: List[str]
    recommended_topics: List[str]
    warning: Optional[str] = None


@router.post("/classify", response_model=EnglishClassifyResponse)
def classify_english(req: EnglishQuestion):
    result = english_classifier.classify(req.question)
    return EnglishClassifyResponse(
        subject=result.subject,
        category=result.category,
        subtype=result.subtype,
        confidence=result.confidence,
    )


@router.post("/solve", response_model=EnglishSolveResponse)
def solve_english(req: EnglishQuestion):
    classification = english_classifier.classify(req.question)
    result = english_solver.solve(req.question, classification.category, classification.subtype)
    return EnglishSolveResponse(
        category=result.category,
        subtype=result.subtype,
        answer=result.answer,
        explanation=result.explanation,
        grammar_points=result.grammar_points,
        vocabulary=result.vocabulary,
        recommended_topics=result.recommended_topics,
        warning=result.warning,
    )
