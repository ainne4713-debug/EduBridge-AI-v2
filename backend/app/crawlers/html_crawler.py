"""
HtmlCrawler: crawls HTML pages from allowlisted URLs.
Uses BeautifulSoup for parsing.
"""
import httpx
from bs4 import BeautifulSoup
from app.crawlers.base_crawler import BaseCrawler, CrawlResult, CrawledResource, USER_AGENT


class HtmlCrawler(BaseCrawler):
    def _do_crawl(self, url: str, entry: dict) -> CrawlResult:
        source_name = entry.get("name", "Unknown")
        try:
            for attempt in range(self.max_retries):
                try:
                    with httpx.Client(timeout=self.timeout, follow_redirects=True) as client:
                        resp = client.get(url, headers={"User-Agent": USER_AGENT})
                        resp.raise_for_status()
                        break
                except httpx.HTTPError as e:
                    if attempt == self.max_retries - 1:
                        return CrawlResult(success=False, error=f"HTTP 錯誤：{e}")

            soup = BeautifulSoup(resp.text, "html.parser")
            title = soup.find("title")
            title_text = title.get_text(strip=True) if title else "Untitled"

            description = ""
            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc and meta_desc.get("content"):
                description = meta_desc["content"]

            resource = CrawledResource(
                title=title_text,
                description=description,
                source_url=url,
                source_name=source_name,
                topic="general",
            )
            return CrawlResult(success=True, resources=[resource])

        except Exception as e:
            return CrawlResult(success=False, error=str(e))


class LocalTestCrawler(BaseCrawler):
    """
    Crawler for local test HTML files.
    Used to validate crawler logic without real network requests.
    """
    def __init__(self, html_content: str = "", **kwargs):
        super().__init__(**kwargs)
        self.html_content = html_content or self._default_test_html()

    def _default_test_html(self) -> str:
        return """
        <html>
        <head>
            <title>一元二次方程式教學 - 測試頁面</title>
            <meta name="description" content="學習如何用因式分解、配方法和公式法求解一元二次方程式">
        </head>
        <body>
            <h1>一元二次方程式</h1>
            <p>本課程介紹三種解法：因式分解、配方法、求根公式。</p>
            <ul>
                <li>前置知識：因式分解基礎</li>
                <li>適合程度：高中一年級</li>
                <li>課程時長：30 分鐘</li>
            </ul>
        </body>
        </html>
        """

    def _do_crawl(self, url: str, entry: dict) -> CrawlResult:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(self.html_content, "html.parser")

        title_tag = soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else "Test Page"

        meta_desc = soup.find("meta", attrs={"name": "description"})
        description = meta_desc["content"] if meta_desc and meta_desc.get("content") else ""

        resource = CrawledResource(
            title=title,
            description=description,
            source_url=url,
            source_name=entry.get("name", "LocalTest"),
            topic="一元二次方程式",
            difficulty="intermediate",
            content_type="article",
        )
        return CrawlResult(success=True, resources=[resource])
