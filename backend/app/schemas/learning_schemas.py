from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime


class LearningRecordCreate(BaseModel):
    question: str
    category: str
    subtype: Optional[str] = None
    correct: Optional[bool] = None
    error_type: Optional[str] = None
    hint_count: int = 0
    time_spent: Optional[float] = None


class LearningRecordOut(LearningRecordCreate):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class CategoryDetail(BaseModel):
    score: Optional[float] = None
    attempted_count: int
    correct_count: int
    status: str  # "no_data" | "insufficient" | "ready"


class LearningProfile(BaseModel):
    scores: Dict[str, float]
    categories: Dict[str, CategoryDetail] = {}
    total_questions: int
    correct_count: int
