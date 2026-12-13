from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.sql import func
from app.database import Base


class AssessmentRecord(Base):
    __tablename__ = "assessment_records"

    owner = Column(String(64), index=True, nullable=False)
    id = Column(Integer, primary_key=True, index=True)
    # RIASEC scores (0-25 each)
    score_r = Column(Float, nullable=False)  # Realistic
    score_i = Column(Float, nullable=False)  # Investigative
    score_a = Column(Float, nullable=False)  # Artistic
    score_s = Column(Float, nullable=False)  # Social
    score_e = Column(Float, nullable=False)  # Enterprising
    score_c = Column(Float, nullable=False)  # Conventional
    # Holland Code (top 2-3 types)
    holland_code = Column(String, nullable=False)
    # Raw answers (JSON array of 30 integers)
    raw_answers = Column(JSON, nullable=True)
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
