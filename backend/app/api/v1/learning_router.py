from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.learning_schemas import LearningRecordCreate, LearningRecordOut, LearningProfile
from app.repositories.learning_repo import learning_repo

router = APIRouter(prefix="/learning", tags=["Learning"])


@router.post("/records", response_model=LearningRecordOut)
def create_record(record: LearningRecordCreate, db: Session = Depends(get_db)):
    return learning_repo.create(db, record)


@router.get("/records", response_model=List[LearningRecordOut])
def get_records(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return learning_repo.get_all(db, skip=skip, limit=limit)


@router.get("/profile", response_model=LearningProfile)
def get_profile(db: Session = Depends(get_db)):
    data = learning_repo.get_profile(db)
    return LearningProfile(**data)
