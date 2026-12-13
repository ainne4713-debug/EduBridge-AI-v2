from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class EducationResource(Base):
    __tablename__ = "education_resources"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    subject = Column(String, nullable=False)
    topic = Column(String, nullable=False)
    difficulty = Column(String, nullable=False)  # beginner/intermediate/advanced
    language = Column(String, default="zh-TW")
    source_name = Column(String, nullable=False)
    source_url = Column(String, nullable=False)
    content_type = Column(String, nullable=False)  # video/article/exercise/course
    duration_minutes = Column(Integer, nullable=True)
    prerequisites = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
