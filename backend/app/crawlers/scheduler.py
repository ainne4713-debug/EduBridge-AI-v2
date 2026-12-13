# -*- coding: utf-8 -*-
"""
Crawler Scheduler: runs crawl_all_enabled on a daily schedule.
Uses threading to avoid blocking the main FastAPI event loop.
"""
import threading
import time
import logging
from datetime import datetime

logger = logging.getLogger("crawler_scheduler")

_scheduler_running = False
_last_run: str | None = None
_last_result: dict | None = None


def _run_crawl(max_pages: int = 15):
    """Execute crawl in a separate thread."""
    global _last_run, _last_result
    try:
        from app.database import SessionLocal
        from app.crawlers.crawl_service import crawl_all_enabled

        db = SessionLocal()
        try:
            results = crawl_all_enabled(db, max_pages_per_site=max_pages)
            total_added = sum(r["resources_added"] for r in results)
            # Also crawl activities
            from app.crawlers.activity_crawler import crawl_activities
            activity_results = crawl_activities(db)
            _last_run = datetime.now().isoformat()
            _last_result = {
                "timestamp": _last_run,
                "total_added": total_added,
                "max_pages_used": max_pages,
                "details": results,
                "activities": activity_results,
            }
            logger.info(f"Scheduled crawl completed: +{total_added} resources (max_pages={max_pages})")
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Scheduled crawl failed: {e}")
        _last_result = {"timestamp": datetime.now().isoformat(), "error": str(e)}


def _scheduler_loop(interval_hours: int = 24):
    """Background loop that runs crawl at fixed intervals."""
    global _scheduler_running
    first_run = True
    while _scheduler_running:
        if first_run:
            _run_crawl(max_pages=100)  # First run: crawl more pages
            first_run = False
        else:
            _run_crawl(max_pages=25)   # Daily: only check for new content
        # Sleep in small chunks so we can stop gracefully
        for _ in range(interval_hours * 3600):
            if not _scheduler_running:
                break
            time.sleep(1)


def start_scheduler(interval_hours: int = 24):
    """Start the background crawler scheduler."""
    global _scheduler_running
    if _scheduler_running:
        return
    _scheduler_running = True
    thread = threading.Thread(target=_scheduler_loop, args=(interval_hours,), daemon=True)
    thread.start()
    logger.info(f"Crawler scheduler started (interval: {interval_hours}h)")


def stop_scheduler():
    """Stop the background crawler scheduler."""
    global _scheduler_running
    _scheduler_running = False


def get_scheduler_status() -> dict:
    """Return current scheduler status."""
    return {
        "running": _scheduler_running,
        "last_run": _last_run,
        "last_result": _last_result,
    }
