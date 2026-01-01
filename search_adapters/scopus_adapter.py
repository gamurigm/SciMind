"""
Scopus Adapter - Uses Selenium for scraping search results.
"""
import os
import time
import logging
import uuid
import asyncio
from typing import List, Optional
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

from search_adapters.base_adapter import SearchSourceAdapter
from app.schemas import Paper, SearchSource, PaperStatus

logger = logging.getLogger("scimind")

class ScopusAdapter(SearchSourceAdapter):
    """Adapter for Scopus using Selenium scraping."""
    
    source = SearchSource.SCOPUS
    
    def __init__(self):
        self.email = os.getenv("SCOPUS_INSTITUTION_EMAIL", "")
        self.password = os.getenv("SCOPUS_PASSWORD", "")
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
        driver = webdriver.Chrome(service=service, options=chrome_options)
        return driver

    async def search(
        self, 
        query: str, 
        max_results: int = 10,
        date_range: Optional[tuple] = None
    ) -> List[Paper]:
        """Search Scopus using Selenium."""
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, self._sync_search, query, max_results, date_range)

    def _sync_search(self, query: str, max_results: int, date_range: Optional[tuple]) -> List[Paper]:
        driver = self._create_driver()
        papers = []
        try:
            # 1. Login/Access check
            logger.info("Starting Scopus flow (Institutional Path)...")
            driver.get("https://www.scopus.com/")
            time.sleep(5)
            
            def save_debug_screenshot(name):
                try:
                    path = f"debug_scopus_{name}_{int(time.time())}.png"
                    driver.save_screenshot(path)
                    logger.info(f"Debug screenshot saved to {path}")
                except:
                    pass

            # Handle cookies
            try:
                cookie_btn = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.ID, "onetrust-accept-btn-handler"))
                )
                cookie_btn.click()
                logger.info("Cookies accepted.")
            except:
                pass

            # Click "Check Scopus access"
            try:
                check_access = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "a[title='Check Scopus access'], .text-link[title='Check Scopus access'], a[href*='checkaccess']"))
                )
                check_access.click()
                logger.info("Clicked 'Check Scopus access'.")
            except:
                logger.info("Check access button not found via title, trying direct navigation.")
                driver.get("https://id.elsevier.com/as/authorization.oauth2?platSite=SC/scopus")

            # Identification page (Organization search)
            try:
                input_field = WebDriverWait(driver, 15).until(
                    EC.presence_of_element_located((By.ID, "bdd-email"))
                )
                logger.info("On identification page. Searching for ESPE...")
                input_field.clear()
                input_field.send_keys("Universidad de las Fuerzas Armadas ESPE")
                
                try:
                    search_btn = driver.find_element(By.ID, "bdd-els-searchBtn")
                    search_btn.click()
                except:
                    input_field.send_keys(Keys.ENTER)
                
                time.sleep(4)
                
                # Select the institution from the result list
                try:
                    # Look for the result list button
                    inst_btn = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "#bdd-institution-resultList button, button[id*='institution-result']"))
                    )
                    inst_btn.click()
                    logger.info("Institution 'ESPE' selected.")
                except:
                    logger.warning("Could not click institution button. Trying direct email entry as fallback.")
                    input_field.clear()
                    input_field.send_keys(self.email)
                    input_field.send_keys(Keys.ENTER)
                
                time.sleep(5)
            except Exception as e:
                logger.error(f"Identification step failed: {e}")
                save_debug_screenshot("id_step_fail")

            # Login Credentials (ESPE/CEDIA)
            try:
                # Check for redirection to ESPE or existence of username field
                if "espe.cedia.edu.ec" in driver.current_url or len(driver.find_elements(By.ID, "username")) > 0:
                    logger.info("On ESPE/CEDIA login page.")
                    u_field = WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.ID, "username")))
                    u_field.clear()
                    u_field.send_keys("gomurillo")
                    p_field = driver.find_element(By.ID, "password")
                    p_field.clear()
                    p_field.send_keys(self.password)
                    
                    # Submit ESPE form
                    submit_clicked = False
                    for selector in [(By.ID, "submit_button"), (By.NAME, "_eventId_proceed"), (By.CSS_SELECTOR, "button[type='submit']")]:
                        btns = driver.find_elements(*selector)
                        if btns and btns[0].is_displayed():
                            btns[0].click()
                            submit_clicked = True
                            break
                    if not submit_clicked:
                        p_field.send_keys(Keys.ENTER)
                    logger.info("ESPE credentials submitted.")
                
                # Alternate: Elsevier Password page
                elif len(driver.find_elements(By.ID, "bdd-password")) > 0:
                    logger.info("On Elsevier password page.")
                    p_field = driver.find_element(By.ID, "bdd-password")
                    p_field.send_keys(self.password)
                    try:
                        driver.find_element(By.ID, "bdd-elsPrimaryBtn").click()
                    except:
                        p_field.send_keys(Keys.ENTER)
                    logger.info("Elsevier password submitted.")
                
                else:
                    logger.warning(f"Unexpected login page state. URL: {driver.current_url}")
                    save_debug_screenshot("unexpected_login_state")

            except Exception as e:
                logger.error(f"Credential submission failed: {e}")
                save_debug_screenshot("cred_step_fail")

            time.sleep(12) 

            # 2. Search Navigation
            logger.info(f"Navigating to Scopus Search... Current URL: {driver.current_url}")
            driver.get("https://www.scopus.com/search/form.uri?display=basic")
            time.sleep(5)
            
            # Handle 'Access Scopus' or 'Welcome' page
            try:
                btns = driver.find_elements(By.XPATH, "//button[contains(text(), 'Access Scopus') or contains(text(), 'Continue')]")
                if btns:
                    btns[0].click()
                    time.sleep(5)
            except:
                pass

            if "search/form.uri" not in driver.current_url:
                 # Last attempt to bypass
                 driver.get("https://www.scopus.com/search/form.uri?display=basic")
                 time.sleep(5)

            # Perform Search
            search_input = WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.ID, "searchterm1"))
            )
            search_input.clear()
            search_input.send_keys(query)
            search_input.send_keys(Keys.ENTER)
            logger.info("Search submitted.")
            
            time.sleep(12)

            # 3. Parse Results
            result_rows = driver.find_elements(By.CSS_SELECTOR, ".docTitle, .ddmDocTitle, a[id^='resultTitle']")
            logger.info(f"Found {len(result_rows)} potential result rows.")
            
            for i, row in enumerate(result_rows[:max_results]):
                try:
                    title = row.text.strip()
                    if not title: continue
                    url = row.get_attribute("href")
                    
                    authors = []
                    year = None
                    try:
                        # Find parent row container
                        parent = row
                        for _ in range(5):
                            parent = parent.find_element(By.XPATH, "..")
                            if parent.tag_name == "tr": break
                        
                        auth_list = parent.find_elements(By.CSS_SELECTOR, ".authorList, .ddmAuthorList")
                        authors = [a.text.strip() for a in auth_list if a.text]
                        
                        date_elem = parent.find_element(By.CSS_SELECTOR, ".ddmPubDate, td:nth-child(3)")
                        import re
                        match = re.search(r'\b(19|20)\d{2}\b', date_elem.text)
                        if match: year = int(match.group())
                    except:
                        pass

                    paper = Paper(
                        id=str(uuid.uuid4())[:8],
                        title=title,
                        url=url,
                        abstract="Scraped from Scopus.",
                        authors=authors,
                        year=year,
                        source=SearchSource.SCOPUS,
                        status=PaperStatus.PENDING
                    )
                    papers.append(paper)
                except Exception as e:
                    logger.error(f"Error parsing result {i}: {e}")

        except Exception as e:
            logger.error(f"Scopus sync search failed: {e}")
        finally:
            driver.quit()
            
        return papers

    def get_syntax_help(self) -> str:
        return 'TITLE-ABS-KEY("machine learning") AND YEAR > 2020'

    def validate_query(self, query: str) -> tuple:
        if not query or len(query.strip()) < 3:
            return (False, "Query too short")
        return (True, "")
