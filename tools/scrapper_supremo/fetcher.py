import asyncio
from typing import List, Optional
import requests
try:
    from crawl4ai import AsyncWebCrawler, BrowserConfig
    from crawl4ai import CrawlerRunConfig
    CRAWL4AI_AVAILABLE = True
except ImportError:
    AsyncWebCrawler = None
    BrowserConfig = None
    CrawlerRunConfig = None
    CRAWL4AI_AVAILABLE = False


class _FakeResult:
    def __init__(self, url: str, success: bool, markdown: str = "", html: str = "", error_message: Optional[str] = None):
        self.url = url
        self.success = success
        self.markdown = markdown
        self.html = html
        self.error_message = error_message
        self.links = {"internal": []}


class Fetcher:
    """Wrapper that uses Playwright-based AsyncWebCrawler by default but can
    fall back to a lightweight HTTP-only fetcher using `requests` when
    `http_only=True`.
    """

    def __init__(self, browser_config: Optional[BrowserConfig] = None, http_only: bool = False):
        if not CRAWL4AI_AVAILABLE:
            self.http_only = True
            self.browser_config = None
        else:
            self.http_only = http_only
            self.browser_config = browser_config or BrowserConfig(headless=True)
            
        self._crawler = None

    async def __aenter__(self):
        if self.http_only:
            # nothing to start for requests-based mode
            return self
        self._crawler = AsyncWebCrawler(config=self.browser_config)
        await self._crawler.start()
        return self

    async def __aexit__(self, exc_type, exc, tb):
        if self._crawler:
            await self._crawler.close()

    async def arun(self, url: str, config: Optional[CrawlerRunConfig] = None, session_id: Optional[str] = None):
        if self.http_only:
            try:
                r = requests.get(url, timeout=15)
                r.raise_for_status()
                html = r.text
                # Minimal markdown fallback: store html as markdown
                return _FakeResult(url=url, success=True, markdown=html, html=html)
            except Exception as e:
                return _FakeResult(url=url, success=False, error_message=str(e))

        return await self._crawler.arun(url=url, config=config, session_id=session_id)

    async def arun_many(self, urls: List[str], config: Optional[CrawlerRunConfig] = None, dispatcher=None):
        if self.http_only:
            results = []
            for u in urls:
                res = await self.arun(u, config=config)
                results.append(res)
            return results

        return await self._crawler.arun_many(urls=urls, config=config, dispatcher=dispatcher)
