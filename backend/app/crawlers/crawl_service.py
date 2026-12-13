# -*- coding: utf-8 -*-
"""
CrawlService: orchestrates crawling from allowlisted sites.
- Respects rate limits
- Deduplicates by source_url
- Saves to database via resource_repo
"""
import time
import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List, Dict
from sqlalchemy.orm import Session

from app.crawlers.base_crawler import load_allowlist, USER_AGENT, CrawledResource
from app.models.resource import EducationResource
from app.schemas.resource_schemas import ResourceCreate

# Topic detection keywords
TOPIC_KEYWORDS = {
    "algebra": ["algebra", "\u4ee3\u6578", "\u65b9\u7a0b\u5f0f", "\u56e0\u5f0f", "\u591a\u9805\u5f0f", "\u51fd\u6578"],
    "calculus": ["calculus", "\u5fae\u7a4d\u5206", "\u5fae\u5206", "\u7a4d\u5206", "\u6975\u9650"],
    "geometry": ["geometry", "\u5e7e\u4f55", "\u4e09\u89d2", "\u5713", "\u5ea7\u6a19"],
    "statistics": ["statistics", "probability", "\u7d71\u8a08", "\u6a5f\u7387", "\u6392\u5217", "\u7d44\u5408"],
    "linear_algebra": ["linear algebra", "\u7dda\u6027\u4ee3\u6578", "\u77e9\u9663", "\u5411\u91cf"],
    "arithmetic": ["arithmetic", "pre-algebra", "\u7b97\u8853", "\u56db\u5247", "\u5206\u6578", "\u5c0f\u6578"],
}

DIFFICULTY_KEYWORDS = {
    "beginner": ["\u5165\u9580", "\u57fa\u790e", "basic", "intro", "\u4e03\u5e74", "7th", "pre-"],
    "intermediate": ["\u4e2d\u7d1a", "\u9032\u968e", "\u516b\u5e74", "\u4e5d\u5e74", "\u9ad8\u4e00", "\u9ad8\u4e8c"],
    "advanced": ["\u9ad8\u7d1a", "advanced", "\u5927\u5b78", "university", "\u7814\u7a76\u6240"],
}


def _detect_topic(text: str) -> str:
    text_lower = text.lower()
    for topic, keywords in TOPIC_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            return topic
    return "mathematics"


def _detect_difficulty(text: str) -> str:
    text_lower = text.lower()
    for diff, keywords in DIFFICULTY_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            return diff
    return "intermediate"


def _extract_links_from_page(url: str, html: str, allowed_paths: List[str]) -> List[str]:
    """Extract internal links that match allowed paths."""
    soup = BeautifulSoup(html, "html.parser")
    base_parsed = urlparse(url)
    base_domain = f"{base_parsed.scheme}://{base_parsed.netloc}"
    links = set()

    for a in soup.find_all("a", href=True):
        href = a["href"]
        full_url = urljoin(base_domain, href)
        parsed = urlparse(full_url)

        # Only same domain
        if parsed.netloc != base_parsed.netloc:
            continue

        # Must match allowed paths
        if any(parsed.path.startswith(p) for p in allowed_paths):
            # Skip anchors, query-heavy pages, auth pages
            if "#" not in href and "login" not in href and "signup" not in href:
                links.add(full_url.split("#")[0].split("?")[0])

    return list(links)[:50]  # Cap at 50


def crawl_site(entry: Dict, db: Session, max_pages: int = 20) -> Dict:
    """Crawl a single allowlisted site and save new resources."""
    name = entry["name"]
    base_url = entry["base_url"]
    allowed_paths = entry.get("allowed_paths", ["/"])
    rate_limit = entry.get("rate_limit_seconds", 3)
    max_p = min(entry.get("max_pages", 20), max_pages)

    # Get existing URLs to avoid duplicates
    existing_urls = set(
        url for (url,) in db.query(EducationResource.source_url).all()
    )

    results = {"site": name, "pages_crawled": 0, "resources_added": 0, "errors": []}

    # Start with seed URLs
    seed_urls = [base_url + p for p in allowed_paths]
    to_visit = list(seed_urls)
    visited = set()

    with httpx.Client(timeout=15, follow_redirects=True) as client:
        while to_visit and results["pages_crawled"] < max_p:
            url = to_visit.pop(0)
            if url in visited:
                continue
            visited.add(url)

            try:
                time.sleep(rate_limit)
                resp = client.get(url, headers={"User-Agent": USER_AGENT})
                if resp.status_code != 200:
                    results["errors"].append(f"{url} -> {resp.status_code}")
                    continue

                results["pages_crawled"] += 1
                html = resp.text
                soup = BeautifulSoup(html, "html.parser")

                # Extract page info
                title_tag = soup.find("title")
                title = title_tag.get_text(strip=True) if title_tag else ""
                meta_desc = soup.find("meta", attrs={"name": "description"})
                description = meta_desc.get("content", "") if meta_desc else ""

                # Only save if it looks like a course/topic page (has meaningful title)
                if title and len(title) > 5 and url not in existing_urls:
                    topic = _detect_topic(title + " " + description)
                    difficulty = _detect_difficulty(title + " " + description + " " + url)

                    resource = EducationResource(
                        title=f"{name}\uff5c{title}",
                        description=description[:500] if description else None,
                        subject="mathematics",
                        topic=topic,
                        difficulty=difficulty,
                        language="zh-TW" if any(ord(c) > 0x4e00 for c in title) else "en",
                        source_name=name,
                        source_url=url,
                        content_type="course",
                        duration_minutes=None,
                        prerequisites=None,
                    )
                    db.add(resource)
                    db.commit()
                    existing_urls.add(url)
                    results["resources_added"] += 1

                # Discover more links
                new_links = _extract_links_from_page(url, html, allowed_paths)
                for link in new_links:
                    if link not in visited and link not in to_visit:
                        to_visit.append(link)

            except Exception as e:
                results["errors"].append(f"{url} -> {str(e)[:100]}")

    return results


def crawl_all_enabled(db: Session, max_pages_per_site: int = 15) -> List[Dict]:
    """Crawl all enabled sites in allowlist."""
    allowlist = load_allowlist()
    all_results = []

    for entry in allowlist:
        if not entry.get("enabled", False):
            continue
        if entry["base_url"].startswith("http://localhost"):
            continue  # Skip local test sites

        result = crawl_site(entry, db, max_pages=max_pages_per_site)
        all_results.append(result)

    return all_results
