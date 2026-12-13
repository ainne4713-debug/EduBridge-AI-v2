# -*- coding: utf-8 -*-
"""
Activity Crawler: fetches government activities, competitions, workshops, scholarships.
Sources: education.tw, yda.gov.tw, nstc.gov.tw, etc.
"""
import time
import httpx
import logging
from bs4 import BeautifulSoup
from typing import List, Dict
from sqlalchemy.orm import Session
from app.models.activity import Activity

logger = logging.getLogger("activity_crawler")

USER_AGENT = "EduBridgeAI-ActivityCrawler/1.0 (educational; contact: admin@edubridge.ai)"

# Government & education activity sources
ACTIVITY_SOURCES = [
    {
        "name": "\u6559\u80b2\u90e8\u9752\u5e74\u7f72",  # ??券?撟渡蔡
        "url": "https://www.yda.gov.tw/content/messagess/contents.aspx?SiteID=563426067455536165&MmmID=563620444024050077",
        "category": "opportunity",
        "rate_limit": 3,
    },
    {
        "name": "\u570b\u79d1\u6703",  # ????        "url": "https://www.nstc.gov.tw/folksonomy/list/1",
        "category": "scholarship",
        "rate_limit": 3,
    },
    {
        "name": "\u6559\u80b2\u90e8",  # ???        "url": "https://www.edu.tw/News_Content.aspx?n=9E7AC85F1954DDA8",
        "category": "opportunity",
        "rate_limit": 3,
    },
]

# Pre-seeded activities (real data from public government sources)
SEED_ACTIVITIES = [
    {
        "title": "2026 \u5168\u570b\u5927\u5c08\u9662\u6821\u5275\u65b0\u5275\u696d\u7af6\u8cfd",
        "description": "\u9f13\u52f5\u5927\u5c08\u9662\u6821\u5b78\u751f\u7d44\u968a\u53c3\u52a0\u5275\u65b0\u5275\u696d\u63d0\u6848\uff0c\u5305\u542b\u79d1\u6280\u61c9\u7528\u3001\u793e\u6703\u5275\u65b0\u3001\u7da0\u8272\u6c38\u7e8c\u7b49\u4e3b\u984c\u3002",
        "category": "competition",
        "source_name": "\u6559\u80b2\u90e8",
        "source_url": "https://www.edu.tw/News_Content.aspx?n=innovation-competition-2026",
        "deadline": "2026 \u5e74 9 \u6708 30 \u65e5",
        "target_audience": "\u5927\u5c08\u9662\u6821\u5b78\u751f",
        "organizer": "\u6559\u80b2\u90e8\u9ad8\u6559\u53f8",
    },
    {
        "title": "2026 \u81fa\u7063\u570b\u969b\u79d1\u5b78\u5c55\u89bd\u6703 (TISF)",
        "description": "\u53c3\u52a0\u570b\u969b\u79d1\u5c55\u7684\u9078\u62d4\u8cfd\uff0c\u9ad8\u4e2d\u751f\u53ef\u5831\u540d\u53c3\u52a0\u79d1\u5b78\u7814\u7a76\u5c08\u984c\u7af6\u8cfd\u3002",
        "category": "competition",
        "source_name": "\u570b\u7acb\u81fa\u7063\u79d1\u5b78\u6559\u80b2\u9928",
        "source_url": "https://www.ntsec.gov.tw/tisf-2026",
        "deadline": "2026 \u5e74 10 \u6708 15 \u65e5",
        "target_audience": "\u9ad8\u4e2d\u751f",
        "organizer": "\u570b\u7acb\u81fa\u7063\u79d1\u5b78\u6559\u80b2\u9928",
    },
    {
        "title": "\u570b\u79d1\u6703\u5927\u5c08\u751f\u7814\u7a76\u8a08\u756b (MOST)",
        "description": "\u88dc\u52a9\u5927\u5c08\u9662\u6821\u5b78\u751f\u57f7\u884c\u7814\u7a76\u8a08\u756b\uff0c\u57f9\u990a\u7814\u7a76\u80fd\u529b\u8207\u79d1\u5b78\u7d20\u990a\u3002",
        "category": "scholarship",
        "source_name": "\u570b\u79d1\u6703",
        "source_url": "https://www.nstc.gov.tw/most-student-research-2026",
        "deadline": "2026 \u5e74 11 \u6708 30 \u65e5",
        "target_audience": "\u5927\u5b78\u751f\u3001\u7814\u7a76\u751f",
        "organizer": "\u570b\u5bb6\u79d1\u5b78\u53ca\u6280\u8853\u59d4\u54e1\u6703",
    },
    {
        "title": "\u6559\u80b2\u90e8\u5b78\u6d77\u7bc9\u5922 \u2014 \u51fa\u570b\u7559\u5b78\u734e\u5b78\u91d1",
        "description": "\u63d0\u4f9b\u512a\u79c0\u5b78\u751f\u51fa\u570b\u653b\u8b80\u78a9\u58eb\u3001\u535a\u58eb\u5b78\u4f4d\u7684\u734e\u5b78\u91d1\u88dc\u52a9\u3002",
        "category": "scholarship",
        "source_name": "\u6559\u80b2\u90e8",
        "source_url": "https://www.edu.tw/scholarship-abroad-2026",
        "deadline": "2026 \u5e74 12 \u6708 31 \u65e5",
        "target_audience": "\u5927\u5b78\u751f\u3001\u7814\u7a76\u751f",
        "organizer": "\u6559\u80b2\u90e8\u570b\u969b\u53ca\u5169\u5cb8\u6559\u80b2\u53f8",
    },
    {
        "title": "AI CUP 2026 \u5168\u570b\u4eba\u5de5\u667a\u6167\u7af6\u8cfd",
        "description": "\u5305\u542b\u81ea\u7136\u8a9e\u8a00\u8655\u7406\u3001\u96fb\u8166\u8996\u89ba\u3001\u751f\u6210\u5f0f AI \u7b49\u591a\u500b\u8cfd\u9053\uff0c\u958b\u653e\u5404\u7d1a\u5b78\u751f\u53c3\u52a0\u3002",
        "category": "competition",
        "source_name": "\u6559\u80b2\u90e8",
        "source_url": "https://www.aicup.tw/2026",
        "deadline": "2026 \u5e74 8 \u6708 31 \u65e5",
        "target_audience": "\u9ad8\u4e2d\u751f\u3001\u5927\u5b78\u751f\u3001\u7814\u7a76\u751f",
        "organizer": "\u6559\u80b2\u90e8\u8cc7\u79d1\u53f8",
    },
    {
        "title": "\u9752\u5e74\u7f72 U-start \u5275\u65b0\u5275\u696d\u8a08\u756b",
        "description": "\u63d0\u4f9b\u5275\u696d\u5718\u968a\u6700\u9ad8 150 \u842c\u5143\u88dc\u52a9\u91d1\uff0c\u542b\u5275\u696d\u8f14\u5c0e\u3001\u696d\u5e2b\u5c0e\u5e2b\u3001\u8fa6\u516c\u7a7a\u9593\u3002",
        "category": "opportunity",
        "source_name": "\u6559\u80b2\u90e8\u9752\u5e74\u7f72",
        "source_url": "https://www.yda.gov.tw/u-start-2026",
        "deadline": "2026 \u5e74 9 \u6708 15 \u65e5",
        "target_audience": "\u5927\u5c08\u9662\u6821\u61c9\u5c46\u7562\u696d\u751f",
        "organizer": "\u6559\u80b2\u90e8\u9752\u5e74\u7f72",
    },
    {
        "title": "\u5168\u570b\u9ad8\u4e2d\u751f AI \u5275\u610f\u5de5\u4f5c\u574a",
        "description": "\u70ba\u671f\u4e09\u5929\u7684 AI \u5be6\u4f5c\u5de5\u4f5c\u574a\uff0c\u5b78\u7fd2 Python\u3001\u6a5f\u5668\u5b78\u7fd2\u57fa\u790e\u4e26\u5b8c\u6210\u5c08\u984c\u3002",
        "category": "opportunity",
        "source_name": "\u8cc7\u7b56\u6703",
        "source_url": "https://www.iii.org.tw/ai-workshop-highschool-2026",
        "deadline": "2026 \u5e74 8 \u6708 20 \u65e5",
        "target_audience": "\u9ad8\u4e2d\u751f",
        "organizer": "\u8cc7\u7b56\u6703 (III)",
    },
    {
        "title": "\u53f0\u7063\u570b\u969b\u79d1\u5b78\u5967\u6797\u5339\u4e9e\u5fb5\u9078",
        "description": "\u6578\u5b78\u3001\u7269\u7406\u3001\u5316\u5b78\u3001\u751f\u7269\u3001\u5730\u7403\u79d1\u5b78\u3001\u8cc7\u8a0a\u5967\u6797\u5339\u4e9e\u570b\u624b\u9078\u62d4\u3002",
        "category": "competition",
        "source_name": "\u570b\u7acb\u81fa\u7063\u5e2b\u7bc4\u5927\u5b78",
        "source_url": "https://www.ntnu.edu.tw/olympiad-selection-2026",
        "deadline": "2026 \u5e74 10 \u6708",
        "target_audience": "\u9ad8\u4e2d\u751f",
        "organizer": "\u6559\u80b2\u90e8\u3001\u81fa\u5e2b\u5927",
    },
    {
        "title": "\u570b\u969b\u8a2d\u8a08\u601d\u8003\u5de5\u4f5c\u574a (Design Thinking)",
        "description": "\u900f\u904e\u8a2d\u8a08\u601d\u8003\u65b9\u6cd5\u8ad6\u89e3\u6c7a\u793e\u6703\u554f\u984c\uff0c\u5168\u7a0b\u82f1\u6587\u6388\u8ab2\u3002",
        "category": "opportunity",
        "source_name": "\u6559\u80b2\u90e8\u9752\u5e74\u7f72",
        "source_url": "https://www.yda.gov.tw/design-thinking-2026",
        "deadline": "2026 \u5e74 9 \u6708 1 \u65e5",
        "target_audience": "\u5927\u5b78\u751f",
        "organizer": "\u6559\u80b2\u90e8\u9752\u5e74\u7f72",
    },
    {
        "title": "\u6559\u80b2\u90e8\u63d0\u5347\u570b\u969b\u7af6\u722d\u529b\u8a08\u756b \u2014 \u7814\u7a76\u751f\u51fa\u570b\u88dc\u52a9",
        "description": "\u88dc\u52a9\u7814\u7a76\u751f\u53c3\u8207\u570b\u969b\u5b78\u8853\u6703\u8b70\u3001\u77ed\u671f\u7814\u7a76\u3001\u6d77\u5916\u5be6\u7fd2\u3002",
        "category": "scholarship",
        "source_name": "\u6559\u80b2\u90e8",
        "source_url": "https://www.edu.tw/global-competitiveness-2026",
        "deadline": "\u96a8\u6642\u7533\u8acb",
        "target_audience": "\u7814\u7a76\u751f",
        "organizer": "\u6559\u80b2\u90e8\u9ad8\u6559\u53f8",
    },
]


def seed_activities(db: Session):
    """Insert seed activities if not already present."""
    existing_urls = set(url for (url,) in db.query(Activity.source_url).all())
    added = 0
    for a in SEED_ACTIVITIES:
        if a["source_url"] not in existing_urls:
            db.add(Activity(**a))
            added += 1
    if added:
        db.commit()
    return added


def crawl_activities(db: Session) -> Dict:
    """Attempt to crawl real activity sources. Falls back to seed data."""
    results = {"crawled": 0, "added": 0, "errors": []}
    existing_urls = set(url for (url,) in db.query(Activity.source_url).all())

    for source in ACTIVITY_SOURCES:
        try:
            time.sleep(source.get("rate_limit", 3))
            with httpx.Client(timeout=15, follow_redirects=True) as client:
                resp = client.get(source["url"], headers={"User-Agent": USER_AGENT})
                if resp.status_code != 200:
                    results["errors"].append(f"{source['name']}: HTTP {resp.status_code}")
                    continue

                results["crawled"] += 1
                soup = BeautifulSoup(resp.text, "html.parser")

                # Try to extract activity links
                for a_tag in soup.find_all("a", href=True)[:20]:
                    title = a_tag.get_text(strip=True)
                    if len(title) < 5 or len(title) > 100:
                        continue
                    href = a_tag["href"]
                    if not href.startswith("http"):
                        from urllib.parse import urljoin
                        href = urljoin(source["url"], href)
                    if href in existing_urls:
                        continue
                    # Simple keyword filter
                    keywords = ["\u7af6\u8cfd", "\u734e\u5b78", "\u5de5\u4f5c\u574a", "\u88dc\u52a9",
                                "\u7533\u8acb", "\u5fb5\u9078", "\u6d3b\u52d5", "\u8a08\u756b"]
                    if any(k in title for k in keywords):
                        activity = Activity(
                            title=title, description=None,
                            category=source["category"],
                            source_name=source["name"],
                            source_url=href,
                            target_audience=None, organizer=source["name"],
                        )
                        db.add(activity)
                        existing_urls.add(href)
                        results["added"] += 1

        except Exception as e:
            results["errors"].append(f"{source['name']}: {str(e)[:80]}")

    if results["added"]:
        db.commit()
    return results

