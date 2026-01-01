import asyncio
from typing import List, Optional
from .fetcher import Fetcher
from .parser import chunk_markdown_by_headers, html_to_markdown
from .deduper import Deduper
try:
    from .storage_impl import Storage
except Exception:
    from .storage import Storage
from .observability import setup_logging
from crawl4ai import CrawlerRunConfig, CacheMode
from crawl4ai import MemoryAdaptiveDispatcher
import requests
from xml.etree import ElementTree


class ScraperManager:
    def __init__(self, max_concurrent: int = 5, deduper: Optional[Deduper] = None, storage: Optional[Storage] = None, http_only: bool = False):
        """Manager coordinates fetcher, parser, deduper and storage.

        If `deduper` or `storage` are not provided, in-memory SQLite instances
        will be used by default (no hardcoded files).
        """
        setup_logging()
        self.max_concurrent = max_concurrent
        self.deduper = deduper or Deduper()
        self.storage = storage or Storage()
        self.http_only = http_only

    async def run_urls(self, urls: List[str], max_depth: int = 1):
        # Filter already seen
        to_crawl = [u for u in urls if not self.deduper.seen(u)]
        if not to_crawl:
            return

        browser_config = None
        run_config = CrawlerRunConfig(cache_mode=CacheMode.BYPASS)
        dispatcher = MemoryAdaptiveDispatcher(max_session_permit=self.max_concurrent)

        async with Fetcher(browser_config=browser_config, http_only=self.http_only) as fetcher:
            results = await fetcher.arun_many(urls=to_crawl, config=run_config, dispatcher=dispatcher)
            success = 0
            failed = 0
            for res in results:
                url = res.url
                # Guard deduper again in case of race
                if self.deduper.seen(url):
                    print(f"[SKIP] {url} (already seen)")
                    continue
                if res.success:
                    md = res.markdown or ""
                    # If result appears to be HTML or empty, convert it to markdown
                    if (not md and getattr(res, "html", None)) or (md and "<" in md[:200]):
                        html = getattr(res, "html", None) or md
                        md = html_to_markdown(html)
                    chunks = chunk_markdown_by_headers(md)
                    if chunks:
                        self.storage.insert_chunks(url, chunks)
                    print(f"[OK] {url} -> {len(chunks)} chunks")
                    success += 1
                else:
                    print(f"[ERROR] {url} -> {res.error_message}")
                    failed += 1
                # mark as visited regardless to avoid retries
                self.deduper.add(url)
            print(f"Summary: {success} success, {failed} failed, {len(to_crawl)} attempted")

    async def run_single(self, url: str):
        """Fetch a single URL and store chunks."""
        await self.run_urls([url], max_depth=1)

    async def run_sequential(self, urls: List[str], session_id: Optional[str] = None):
        """Crawl URLs sequentially reusing a single session."""
        browser_config = None
        crawl_config = CrawlerRunConfig()
        async with Fetcher(browser_config=browser_config, http_only=self.http_only) as fetcher:
            for url in urls:
                if self.deduper.seen(url):
                    continue
                res = await fetcher.arun(url=url, config=crawl_config, session_id=session_id)
                if res.success:
                    md = res.markdown or ""
                    if (not md and getattr(res, "html", None)) or (md and "<" in md[:200]):
                        md = html_to_markdown(getattr(res, "html", None) or md)
                    chunks = chunk_markdown_by_headers(md)
                    if chunks:
                        self.storage.insert_chunks(url, chunks)
                self.deduper.add(url)

    def _fetch_urls_from_sitemap(self, sitemap_url: str) -> List[str]:
        try:
            r = requests.get(sitemap_url, timeout=15)
            r.raise_for_status()
            root = ElementTree.fromstring(r.content)
            namespace = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
            urls = [loc.text for loc in root.findall('.//ns:loc', namespace) if loc is not None]
            return urls
        except Exception:
            return []

    async def run_sitemap(self, sitemap_url: str, max_concurrent: int = 5):
        urls = self._fetch_urls_from_sitemap(sitemap_url)
        if not urls:
            return
        await self.run_urls(urls, max_depth=1)

    async def run_recursive(self, start_urls: List[str], max_depth: int = 3, max_concurrent: int = 5):
        """Recursively crawl internal links up to `max_depth` (simple implementation)."""
        def normalize(u: str) -> str:
            from urllib.parse import urldefrag
            return urldefrag(u)[0]

        browser_config = None
        run_config = CrawlerRunConfig(cache_mode=CacheMode.BYPASS, stream=False)
        dispatcher = MemoryAdaptiveDispatcher(max_session_permit=max_concurrent)

        visited = set()
        current_urls = set([normalize(u) for u in start_urls])

        async with Fetcher(browser_config=browser_config, http_only=self.http_only) as fetcher:
            for depth in range(max_depth):
                urls_to_crawl = [u for u in current_urls if u not in visited]
                if not urls_to_crawl:
                    break
                results = await fetcher.arun_many(urls=urls_to_crawl, config=run_config, dispatcher=dispatcher)
                next_level = set()
                for res in results:
                    u = normalize(res.url)
                    visited.add(u)
                    if res.success:
                        md = res.markdown or ""
                        if (not md and getattr(res, "html", None)) or (md and "<" in md[:200]):
                            md = html_to_markdown(getattr(res, "html", None) or md)
                        chunks = chunk_markdown_by_headers(md)
                        if chunks:
                            self.storage.insert_chunks(u, chunks)
                        links = getattr(res, "links", {})
                        for link in links.get("internal", []):
                            href = link.get("href")
                            if href:
                                nh = normalize(href)
                                if nh not in visited:
                                    next_level.add(nh)
                    self.deduper.add(u)
                current_urls = next_level

    def close(self):
        try:
            self.deduper.close()
            self.storage.close()
        except Exception:
            pass


# No hardcoded runnable example in module. Use `run_cli.py` or import `ScraperManager`
