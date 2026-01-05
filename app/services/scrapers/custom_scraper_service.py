import asyncio
import logging
import sys
import os
from typing import Dict, Any, List

# Add the tools directory to sys.path so we can import scrapper_supremo
TOOLS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../tools"))
if TOOLS_DIR not in sys.path:
    sys.path.append(TOOLS_DIR)

# Correct imports based on tools/scrapper_supremo/fetcher.py and manager.py
from scrapper_supremo.fetcher import Fetcher
from scrapper_supremo.parser import html_to_markdown

try:
    from crawl4ai import CrawlerRunConfig, CacheMode
    CRAWL4AI_AVAILABLE = True
except ImportError:
    CrawlerRunConfig = None
    CacheMode = None
    CRAWL4AI_AVAILABLE = False

logger = logging.getLogger("scimind.services.scrapers.custom")

class CustomScraperService:
    def __init__(self):
        # We don't need a persistent manager if we just run single fetches here
        pass

    async def scrape_url(self, url: str) -> Dict[str, Any]:
        """
        Scrapes a single URL using the 'Scrapper Supremo' Fetcher (crawl4ai)
        and returns structured data compliant with the Paper schema.
        """
        logger.info(f"Scraping custom URL with Scrapper Supremo: {url}")
        
        try:
            # Use Fetcher with context manager
            # Use Fetcher with context manager
            async with Fetcher(http_only=(not CRAWL4AI_AVAILABLE)) as fetcher:
                if CRAWL4AI_AVAILABLE:
                    run_config = CrawlerRunConfig(cache_mode=CacheMode.BYPASS)
                else:
                    run_config = None
                    
                res = await fetcher.arun(url=url, config=run_config)
                
                if not res.success:
                    raise Exception(f"Failed to fetch {url}: {res.error_message}")

                # Get content (markdown preferred, fallback to HTML converted)
                content_md = res.markdown or ""
                if not content_md and res.html:
                    content_md = html_to_markdown(res.html)

                # Basic extraction (Title/Abstract simulation from content)
                # Ideally, we would use an LLM or specific parser here.
                # For now, we extract the first few lines as title/abstract
                lines = [l for l in content_md.split('\n') if l.strip()]
                title = lines[0].replace('#', '').strip() if lines else "Untitled Web Resource"
                abstract = "\n".join(lines[1:10]) if len(lines) > 1 else "No content available."
                
                # Cleanup title/abstract
                if len(title) > 200: title = title[:200] + "..."
                if len(abstract) > 2000: abstract = abstract[:2000] + "..."

                paper_data = {
                    "id": str(abs(hash(url))),
                    "title": title or "Untitled Web Resource",
                    "abstract": abstract,
                    "url": url,
                    "source": "Custom Scraper",
                    "year": 2024, # Default/Current
                    "authors": ["Web Scraper"],
                    "status": "pending",
                    "manually_added": True,
                    "full_text": content_md # Store full text for RAG/Analysis
                }
                
                return paper_data

        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            raise e

    def close(self):
        pass

custom_scraper = CustomScraperService()
