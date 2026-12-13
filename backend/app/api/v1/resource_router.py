from fastapi import APIRouter, Depends, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.schemas.resource_schemas import ResourceCreate, ResourceOut, RecommendRequest
from app.repositories.resource_repo import resource_repo
from app.services.recommendation_service import get_recommendations

router = APIRouter(prefix="/resources", tags=["Resources"])


@router.post("", response_model=ResourceOut)
def create_resource(resource: ResourceCreate, db: Session = Depends(get_db)):
    return resource_repo.create(db, resource)


@router.get("", response_model=List[ResourceOut])
def get_resources(skip: int = 0, limit: int = 0, db: Session = Depends(get_db)):
    return resource_repo.get_all(db, skip=skip, limit=limit)


@router.get("/search", response_model=List[ResourceOut])
def search_resources(
    keyword: Optional[str] = Query(None),
    subject: Optional[str] = Query(None),
    topic: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    return resource_repo.search(db, keyword=keyword, subject=subject,
                                topic=topic, difficulty=difficulty, language=language)


@router.post("/crawl")
def trigger_crawl(db: Session = Depends(get_db)):
    """Manually trigger crawling of all enabled allowlisted sites."""
    from app.crawlers.crawl_service import crawl_all_enabled
    results = crawl_all_enabled(db, max_pages_per_site=15)
    total_added = sum(r["resources_added"] for r in results)
    return {
        "status": "completed",
        "total_resources_added": total_added,
        "details": results,
    }


@router.get("/crawl/status")
def crawl_status(db: Session = Depends(get_db)):
    """Show crawl allowlist configuration and scheduler status."""
    from app.crawlers.base_crawler import load_allowlist
    from app.crawlers.scheduler import get_scheduler_status
    from app.models.resource import EducationResource
    allowlist = load_allowlist()
    total = db.query(EducationResource).count()
    scheduler = get_scheduler_status()
    return {
        "total_resources": total,
        "scheduler": scheduler,
        "allowlist": [
            {"name": e["name"], "enabled": e.get("enabled", False), "max_pages": e.get("max_pages", 20)}
            for e in allowlist
        ],
    }


router_recommend = APIRouter(prefix="/recommendations", tags=["Recommendations"])


@router_recommend.post("")
def recommend(request: RecommendRequest, db: Session = Depends(get_db)):
    results = get_recommendations(
        db=db,
        student_level=request.student_level,
        category=request.category,
        error_type=request.error_type,
        weak_areas=request.weak_areas,
    )
    return {"recommendations": results}
