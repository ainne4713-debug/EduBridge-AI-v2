from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime
from sqlalchemy.sql import func
from app.database import Base


class LearningRecord(Base):
    __tablename__ = "learning_records"

    owner = Column(String(64), index=True, nullable=False)
    id = Column(Integer, primary_key=True, index=True)
    question = Column(String, nullable=False)
    category = Column(String, nullable=False)
    subtype = Column(String, nullable=True)
    correct = Column(Boolean, nullable=True)
    error_type = Column(String, nullable=True)
    hint_count = Column(Integer, default=0)
    time_spent = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
