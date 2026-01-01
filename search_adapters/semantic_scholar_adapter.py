import os
import time
import uuid
import logging
import asyncio
from typing import List, Optional
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

from search_adapters.base_adapter import SearchSourceAdapter
from app.schemas import Paper, SearchSource, PaperStatus

logger = logging.getLogger("scimind")

class SemanticScholarAdapter(SearchSourceAdapter):
    """Adapter for Semantic Scholar using Selenium scraping to avoid rate limits."""
    
    source = SearchSource.SEMANTIC_SCHOLAR
    
    def __init__(self):
        self.headless = True

    def _create_driver(self):
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=chrome_options)

    async def search(
        self, 
        query: str, 
        max_results: int = 10,
        date_range: Optional[tuple] = None
    ) -> List[Paper]:
        """Search Semantic Scholar using Selenium."""
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, self._sync_search, query, max_results, date_range)

    def _sync_search(self, query: str, max_results: int, date_range: Optional[tuple]) -> List[Paper]:
        driver = self._create_driver()
        papers = []
        try:
            # Format query for URL
            search_url = f"https://www.semanticscholar.org/search?q={query.replace(' ', '+')}"
            if date_range:
                search_url += f"&year%5B0%5D={date_range[0]}&year%5B1%5D={date_range[1]}"
            
            logger.info(f"Searching Semantic Scholar: {search_url}")
            driver.get(search_url)
            time.sleep(5)
            
            # Handle cookie banner
            try:
                # Based on subagent findings, there might be an 'ACCEPT & CONTINUE' button
                # Let's try to click anything that looks like a cookie accept button
                cookie_btns = driver.find_elements(By.XPATH, "//button[contains(text(), 'ACCEPT') or contains(text(), 'Accept')]")
                if cookie_btns:
                    cookie_btns[0].click()
                    time.sleep(1)
            except:
                pass

            # Wait for results
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-test-id='search-result'], .cl-paper-row"))
            )
            
            # Scroll to load more if needed
            if max_results > 10:
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)

            result_elements = driver.find_elements(By.CSS_SELECTOR, "[data-test-id='search-result'], .cl-paper-row")
            
            for i, elem in enumerate(result_elements[:max_results]):
                try:
                    # Title
                    title_elem = elem.find_element(By.CSS_SELECTOR, "[data-test-id='title-link'], .cl-paper-title")
                    title = title_elem.text.strip()
                    url = title_elem.get_attribute("href")
                    
                    # Authors
                    author_elems = elem.find_elements(By.CSS_SELECTOR, ".cl-paper-authors__author-box")
                    authors = [a.text.strip() for a in author_elems if a.text]
                    
                    # Year & Venue
                    year = None
                    try:
                        # Year often follows authors or in a metadata span
                        metadata_text = elem.text
                        import re
                        match = re.search(r'\b(19|20)\d{2}\b', metadata_text)
                        if match:
                            year = int(match.group())
                    except:
                        pass
                        
                    # Abstract (TLDR or snippet)
                    abstract = ""
                    try:
                        abstract_elem = elem.find_element(By.CSS_SELECTOR, ".tldr-abstract-replacement, .cl-paper-snippet")
                        abstract = abstract_elem.text.strip()
                        # Remove "TLDR" prefix if present
                        if abstract.startswith("TLDR"):
                            abstract = abstract[4:].strip()
                    except:
                        pass

                    paper = Paper(
                        id=str(uuid.uuid4())[:8],
                        title=title,
                        url=url,
                        abstract=abstract,
                        authors=authors,
                        year=year,
                        source=SearchSource.SEMANTIC_SCHOLAR,
                        status=PaperStatus.PENDING
                    )
                    papers.append(paper)
                except Exception as e:
                    logger.error(f"Error parsing Semantic Scholar result {i}: {e}")

        except Exception as e:
            logger.error(f"Semantic Scholar scrape failed: {e}")
        finally:
            driver.quit()
            
        return papers

    def get_syntax_help(self) -> str:
        return "Simple text search. Use quotes for phrases."

    def validate_query(self, query: str) -> tuple:
        if not query or len(query.strip()) < 3:
            return (False, "Query too short")
        return (True, "")
