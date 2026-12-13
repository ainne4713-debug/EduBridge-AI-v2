# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.activity import Activity

router = APIRouter(prefix="/activities", tags=["Activities"])


@router.get("")
def get_activities(
    category: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None),
    limit: int = Query(50),
    db: Session = Depends(get_db),
):
    q = db.query(Activity).order_by(Activity.created_at.desc())
    if category:
        q = q.filter(Activity.category == category)
    if keyword:
        from sqlalchemy import or_
        q = q.filter(or_(
            Activity.title.contains(keyword),
            Activity.description.contains(keyword),
            Activity.organizer.contains(keyword),
            Activity.target_audience.contains(keyword),
        ))
    return q.limit(limit).all()


@router.post("")
def create_activity(data: dict, db: Session = Depends(get_db)):
    """Create a single activity."""
    existing = db.query(Activity).filter(Activity.source_url == data.get("source_url")).first()
    if existing:
        return existing
    activity = Activity(**data)
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity


@router.post("/crawl")
def trigger_activity_crawl(db: Session = Depends(get_db)):
    from app.crawlers.activity_crawler import crawl_activities
    results = crawl_activities(db)
    return {"status": "completed", **results}


@router.post("/check-links")
def check_activity_links(db: Session = Depends(get_db)):
    """Check all activity URLs and mark broken ones (don't delete)."""
    import httpx
    activities = db.query(Activity).all()
    checked = 0
    broken = 0

    with httpx.Client(timeout=10, follow_redirects=True, verify=False) as client:
        for a in activities:
            try:
                resp = client.get(a.source_url, headers={"User-Agent": "Mozilla/5.0"})
                if resp.status_code >= 400:
                    a.link_status = "broken"
                    broken += 1
                else:
                    a.link_status = "active"
            except Exception:
                a.link_status = "broken"
                broken += 1
            checked += 1

    db.commit()
    return {"checked": checked, "broken": broken, "active": checked - broken}
