# -*- coding: utf-8 -*-
"""
BaseCrawler: interface for all crawlers.
Rules:
- Only crawl URLs in allowlist
- Respect robots.txt
- Rate-limit requests
- Never bypass login / CAPTCHA
- Store metadata only, not full copyrighted content
"""
import json
import time
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

ALLOWLIST_PATH = Path(__file__).parent / "allowlist.json"
USER_AGENT = "EduBridgeAI-Crawler/1.0 (educational research; contact: admin@edubridge.ai)"


@dataclass
class CrawledResource:
    title: str
    description: str
    source_url: str
    source_name: str
    topic: str
    subject: str = "mathematics"
    difficulty: str = "intermediate"
    content_type: str = "article"
    language: str = "zh-TW"
    duration_minutes: Optional[int] = None
    prerequisites: Optional[str] = None


@dataclass
class CrawlResult:
    success: bool
    resources: List[CrawledResource] = field(default_factory=list)
    error: Optional[str] = None


def load_allowlist() -> List[dict]:
    with open(ALLOWLIST_PATH, encoding="utf-8") as f:
        return json.load(f)


def is_allowed(url: str) -> tuple[bool, Optional[dict]]:
    """Check if URL is in allowlist and enabled."""
    entries = load_allowlist()
    parsed = urlparse(url)
    for entry in entries:
        if not entry.get("enabled", False):
            continue
        base = urlparse(entry["base_url"])
        if parsed.netloc == base.netloc:
            for path in entry.get("allowed_paths", ["/"]):
                if parsed.path.startswith(path):
                    return True, entry
    return False, None


def check_robots(base_url: str, path: str) -> bool:
    """Return True if crawling is allowed by robots.txt."""
    rp = RobotFileParser()
    robots_url = urljoin(base_url, "/robots.txt")
    rp.set_url(robots_url)
    try:
        rp.read()
        return rp.can_fetch(USER_AGENT, urljoin(base_url, path))
    except Exception:
        return True  # If can't read robots.txt, assume allowed


class BaseCrawler(ABC):
    def __init__(self, timeout: int = 10, max_retries: int = 3):
        self.timeout = timeout
        self.max_retries = max_retries

    def crawl(self, url: str) -> CrawlResult:
        allowed, entry = is_allowed(url)
        if not allowed:
            return CrawlResult(success=False, error=f"URL 不在 allowlist 中：{url}")

        if entry and entry.get("respect_robots_txt", True):
            parsed = urlparse(url)
            base = f"{parsed.scheme}://{parsed.netloc}"
            if not check_robots(base, parsed.path):
                return CrawlResult(success=False, error=f"robots.txt 禁止爬取：{url}")

        rate_limit = entry.get("rate_limit_seconds", 1) if entry else 1
        if rate_limit > 0:
            time.sleep(rate_limit)

        return self._do_crawl(url, entry or {})

    @abstractmethod
    def _do_crawl(self, url: str, entry: dict) -> CrawlResult:
        ...

