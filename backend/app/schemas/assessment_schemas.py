from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime


class AssessmentSubmit(BaseModel):
    answers: List[int]  # 30 answers, each 1-5
    scores: Dict[str, float]  # {"R": 20, "I": 15, ...}
    holland_code: str  # e.g. "IR"


class AssessmentResult(BaseModel):
    id: int
    score_r: float
    score_i: float
    score_a: float
    score_s: float
    score_e: float
    score_c: float
    holland_code: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AssessmentAnalysis(BaseModel):
    """Detailed analysis of assessment results."""
    holland_code: str
    primary_type: Dict[str, str]  # {key, name, en, description}
    secondary_type: Dict[str, str]
    tertiary_type: Dict[str, str]
    scores_normalized: Dict[str, float]  # 0-100 per dimension
    personality_traits: List[str]
    suitable_fields: List[str]
    learning_style: str
    study_recommendations: List[str]
    career_directions: List[str]
    strengths: List[str]
    growth_areas: List[str]
    total_assessments: int
