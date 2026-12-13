from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String, nullable=False)  # competition/workshop/scholarship/event
    source_name = Column(String, nullable=False)
    source_url = Column(String, nullable=False, unique=True)
    link_status = Column(String, default="active")  # active / broken / expired
    deadline = Column(String, nullable=True)  # deadline text
    target_audience = Column(String, nullable=True)  # e.g. "大學生", "高中生"
    organizer = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
