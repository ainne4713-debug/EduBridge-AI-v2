from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


from fastapi import Header, HTTPException
from hashlib import sha256
import re


def get_db(x_student: str = Header(default="")):
    if not re.fullmatch("[a-f0-9]{64}", x_student):
        raise HTTPException(401, "需要裝置識別碼")
    db = SessionLocal()
    db.info["owner"] = sha256(x_student.encode()).hexdigest()
    try:
        yield db
    finally:
        db.close()


def init_db():
    from app.models import learning, resource, assessment, activity  # noqa: F401
    Base.metadata.create_all(bind=engine)
