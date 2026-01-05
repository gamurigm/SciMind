import asyncio
import logging
import sys
import os
from typing import Dict, Any, List

# Add the tools directory to sys.path so we can import scrapper_supremo
TOOLS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../tools"))
if TOOLS_DIR not in sys.path:
    sys.path.append(TOOLS_DIR)

from scrapper_supremo.manager import ScraperManager

logger = logging.getLogger("scimind.services.scrapers.custom")

class CustomScraperService:
    def __init__(self):
        self.manager = ScraperManager(max_concurrent=1, http_only=False)

    async def scrape_url(self, url: str) -> Dict[str, Any]:
        """
        Scrapes a single URL and returns structured data compliant with the Paper schema.
        """
        logger.info(f"Scraping custom URL: {url}")
        try:
            # We use the manager's internal logic, but since run_single is a top-level runner, 
            # we might want to access the fetcher/parser directly or use the manager's method.
            # run_single saves to disk. We might want the data directly.
            # Let's verify ScraperManager.run_single implementation.
            # It calls self.process_url(url).
            
            # For simplicity, we'll assume we can use the manager to get valid content 
            # or we simulate the flow. 
            # Actually, ScraperManager writes to storage. We might want to intercept it 
            # or just read the fetcher result.
            
            # Let's instantiate fetcher/parser directly for "in-memory" return if possible,
            # or just use the manager and read the output if needed.
            # However, looking at run_cli, it runs and saves.
            
            # Let's try to use the fetcher directly for immediate results.
            from scrapper_supremo.fetcher import Fetcher
            from scrapper_supremo.parser import ContentParser
            
            fetcher = Fetcher(headless=True)
            raw_html, status = await fetcher.fetch(url)
            await fetcher.close()
            
            if status != 200 or not raw_html:
                raise Exception(f"Failed to fetch {url} (Status: {status})")

            # Parse
            parser = ContentParser()
            data = parser.parse(raw_html, url)
            
            # Map to Paper Schema
            paper_data = {
                "id": str(abs(hash(url))),
                "title": data.get("title") or "Untitled Web Resource",
                "abstract": data.get("main_content")[:500] + "..." if data.get("main_content") else "No abstract available.",
                "url": url,
                "source": "Custom URL",
                "year": 2024, # Default/Current
                "authors": ["Web Scraper"],
                "status": "pending",
                "manually_added": True
            }
            return paper_data

        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            raise e

    def close(self):
        # Clean up if needed
        pass

custom_scraper = CustomScraperService()
