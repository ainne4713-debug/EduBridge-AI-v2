from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime


class ResourceCreate(BaseModel):
    title: str
    description: Optional[str] = None
    subject: str
    topic: str
    difficulty: str
    language: str = "zh-TW"
    source_name: str
    source_url: str
    content_type: str
    duration_minutes: Optional[int] = None
    prerequisites: Optional[str] = None


class ResourceOut(ResourceCreate):
    id: int
    updated_at: datetime

    model_config = {"from_attributes": True}


class ResourceSearchParams(BaseModel):
    keyword: Optional[str] = None
    subject: Optional[str] = None
    topic: Optional[str] = None
    difficulty: Optional[str] = None
    language: Optional[str] = None


class RecommendRequest(BaseModel):
    student_level: str = "high_school"
    category: str
    error_type: Optional[str] = None
    weak_areas: Optional[list] = None
