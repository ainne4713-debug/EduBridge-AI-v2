from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from app.models.resource import EducationResource
from app.schemas.resource_schemas import ResourceCreate


class ResourceRepository:
    def create(self, db: Session, resource: ResourceCreate) -> EducationResource:
        db_resource = EducationResource(**resource.model_dump())
        db.add(db_resource)
        db.commit()
        db.refresh(db_resource)
        return db_resource

    def get_all(self, db: Session, skip: int = 0, limit: int = 0) -> List[EducationResource]:
        q = db.query(EducationResource).offset(skip)
        if limit > 0:
            q = q.limit(limit)
        return q.all()

    def search(
        self, db: Session,
        keyword: Optional[str] = None,
        subject: Optional[str] = None,
        topic: Optional[str] = None,
        difficulty: Optional[str] = None,
        language: Optional[str] = None,
    ) -> List[EducationResource]:
        q = db.query(EducationResource)
        if keyword:
            q = q.filter(
                or_(
                    EducationResource.title.contains(keyword),
                    EducationResource.description.contains(keyword),
                    EducationResource.topic.contains(keyword),
                )
            )
        if subject:
            q = q.filter(EducationResource.subject == subject)
        if topic:
            q = q.filter(EducationResource.topic.contains(topic))
        if difficulty:
            q = q.filter(EducationResource.difficulty == difficulty)
        if language:
            q = q.filter(EducationResource.language == language)
        return q.all()

    def get_by_topic(self, db: Session, topic: str) -> List[EducationResource]:
        return db.query(EducationResource).filter(
            EducationResource.topic.contains(topic)
        ).limit(10).all()


resource_repo = ResourceRepository()
