from pydantic import BaseModel, Field
from typing import List, Optional


class ClassifyRequest(BaseModel):
    question: str = Field(..., min_length=1, description="數學問題文字")


class ClassifyResponse(BaseModel):
    subject: str
    category: str
    subtype: str
    confidence: float


class SolveRequest(BaseModel):
    question: str = Field(..., min_length=1)
    student_level: str = Field(default="high_school",
                               description="elementary/middle_school/high_school/university")


class SolveResponse(BaseModel):
    category: str
    subtype: str
    answer: List[str]
    steps: List[str]
    verified: bool
    status: str = "supported"  # "supported" | "unsupported"
    warning: Optional[str] = None
    recommended_topics: List[str]
