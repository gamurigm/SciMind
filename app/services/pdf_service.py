import os
import logging
import requests
import random
from typing import Optional, Tuple
from bs4 import BeautifulSoup
from app.repositories.document_repository import DocumentRepository

logger = logging.getLogger("scimind.services.pdf")

SCIHUB_DOMAINS = ["https://sci-hub.se", "https://sci-hub.st", "https://sci-hub.ru"]
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36"
]

class PDFService:
    """
    Service focused strictly on PDF downloading and validation (SRP).
    Delegates storage to DocumentRepository.
    """
    def __init__(self, doc_repo: DocumentRepository):
        self.repo = doc_repo

    def _validate_pdf(self, content: bytes) -> bool:
        if len(content) < 5000: return False
        if not content.startswith(b"%PDF-") and b"%PDF-" not in content[:1024]: return False
        return True

    def _download_direct(self, url: str) -> Optional[bytes]:
        try:
            headers = {"User-Agent": random.choice(USER_AGENTS)}
            response = requests.get(url, headers=headers, timeout=30, verify=False)
            if response.status_code == 200 and self._validate_pdf(response.content):
                return response.content
            return None
        except: return None

    def _download_from_scihub(self, identifier: str) -> Optional[bytes]:
        """Attempt to download from Sci-Hub using DOI or URL."""
        headers = {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Cache-Control": "max-age=0",
        }
        
        for domain in SCIHUB_DOMAINS:
            try:
                target_url = f"{domain}/{identifier}"
                logger.info(f"Trying Sci-Hub Fallback: {target_url}")
                
                # Get the Sci-Hub page
                resp = requests.get(target_url, headers=headers, timeout=20, verify=False)
                if resp.status_code != 200: 
                    logger.warning(f"Sci-Hub {domain} returned status {resp.status_code}")
                    continue
                
                # Parse for the PDF link (usually in an iframe or embed)
                soup = BeautifulSoup(resp.content, "html.parser")
                pdf_url = None
                
                # Strategy 1: Look for #pdf iframe or embed
                iframe = soup.find("iframe", {"id": "pdf"}) or soup.find("embed", {"id": "pdf"}) or soup.find("embed", {"base": True})
                if iframe: pdf_url = iframe.get("src")
                
                # Strategy 2: Look for button/link with onclick
                if not pdf_url:
                    # Check buttons and a tags
                    elements = soup.find_all(["button", "a"])
                    for el in elements:
                        onclick = str(el.get("onclick", ""))
                        if "location.href" in onclick:
                            import re
                            match = re.search(r"location\.href='([^']+)'", onclick)
                            if match:
                                pdf_url = match.group(1)
                                break
                                
                # Strategy 3: Look for direct link in "save" button
                if not pdf_url:
                    save_btn = soup.find("div", {"id": "buttons"})
                    if save_btn:
                        link = save_btn.find("a", href=True)
                        if link: 
                            val = link["href"]
                            if val.lower().endswith(".pdf") or "download=true" in val:
                                pdf_url = val

                if pdf_url:
                    # Handle relative URLs
                    if pdf_url.startswith("//"):
                        pdf_url = "https:" + pdf_url
                    elif pdf_url.startswith("/"):
                        pdf_url = domain + pdf_url
                    elif not pdf_url.startswith("http"):
                        # Sometimes it's just the path without leading slash
                        pdf_url = f"{domain}/{pdf_url}"
                        
                    logger.info(f"Found PDF URL on Sci-Hub: {pdf_url}")
                    # Recursively headers for the PDF request
                    pdf_resp = requests.get(pdf_url, headers=headers, timeout=30, verify=False)
                    if pdf_resp.status_code == 200:
                         # Validate PDF magic numbers
                        if self._validate_pdf(pdf_resp.content):
                            logger.info(f"Successfully downloaded PDF from Sci-Hub: {len(pdf_resp.content)} bytes")
                            return pdf_resp.content
                        else:
                            logger.warning("Downloaded content from Sci-Hub was not a valid PDF")
                    else:
                        logger.warning(f"Failed to fetch actual PDF from {pdf_url}: {pdf_resp.status_code}")
                        
            except Exception as e:
                logger.warning(f"Sci-Hub attempt failed for {domain}: {e}")
                continue
                
        logger.error(f"Failed to download from any Sci-Hub mirror: {identifier}")
        return None

    async def process_paper(self, session_id: str, paper_data: dict) -> Tuple[str, dict]:
        url = paper_data.get("url", "")
        doi = paper_data.get("doi", "") or paper_data.get("externalIds", {}).get("DOI", "")
        title = paper_data.get("title", "document")
        
        # 1. Check Cache
        cached = await self.repo.find_pdf(doi, url)
        if cached: return "success", {"source": "cache"}

        # 2. Download
        content = self._download_direct(url)
        
        # 3. Fallback to Sci-Hub
        if not content and doi:
            content = self._download_from_scihub(doi)
            
        # 4. Fallback to Sci-Hub with URL if DOI failed
        if not content and url:
             content = self._download_from_scihub(url)

        if not content: return "download_failed", {"error": "Could not retrieve PDF from direct URL or Sci-Hub"}

        # 5. Store (optional - may fail if DB unavailable)
        filename = "".join(x for x in title if x.isalnum())[:20] + ".pdf"
        file_id = await self.repo.store_pdf(session_id, filename, content, doi, url)
        
        if file_id:
            return "success", {"db_id": file_id, "source": "download", "local_path": filename}
        else:
            # DB unavailable, but download succeeded - still return success
            return "success", {"source": "download_no_cache", "local_path": filename}
# Global instance
from app.repositories.document_repository import document_repo
pdf_service = PDFService(document_repo)
