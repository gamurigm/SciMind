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
        headers = {"User-Agent": random.choice(USER_AGENTS)}
        
        for domain in SCIHUB_DOMAINS:
            try:
                target_url = f"{domain}/{identifier}"
                logger.info(f"Trying Sci-Hub: {target_url}")
                
                # Get the Sci-Hub page
                resp = requests.get(target_url, headers=headers, timeout=15, verify=False)
                if resp.status_code != 200: continue
                
                # Parse for the PDF link (usually in an iframe or embed)
                soup = BeautifulSoup(resp.content, "html.parser")
                
                # Strategy 1: Look for #pdf iframe
                iframe = soup.find("iframe", {"id": "pdf"})
                pdf_url = iframe.get("src") if iframe else None
                
                # Strategy 2: Look for embed
                if not pdf_url:
                    embed = soup.find("embed", {"type": "application/pdf"})
                    pdf_url = embed.get("src") if embed else None
                    
                # Strategy 3: Look for button with onclick
                if not pdf_url:
                    # Sometimes it's a button "save"
                    buttons = soup.find_all("button")
                    for btn in buttons:
                        if "location.href" in str(btn.get("onclick", "")):
                            # Extract URL from onclick string
                            import re
                            match = re.search(r"location\.href='([^']+)'", btn["onclick"])
                            if match:
                                pdf_url = match.group(1)
                                break

                if pdf_url:
                    # Handle relative URLs
                    if pdf_url.startswith("//"):
                        pdf_url = "https:" + pdf_url
                    elif pdf_url.startswith("/"):
                        pdf_url = domain + pdf_url
                        
                    logger.info(f"Found PDF URL on Sci-Hub: {pdf_url}")
                    pdf_resp = requests.get(pdf_url, headers=headers, timeout=30, verify=False)
                    if pdf_resp.status_code == 200 and self._validate_pdf(pdf_resp.content):
                        return pdf_resp.content
                        
            except Exception as e:
                logger.warning(f"Sci-Hub attempt failed for {domain}: {e}")
                continue
                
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

        # 5. Store
        filename = "".join(x for x in title if x.isalnum())[:20] + ".pdf"
        file_id = await self.repo.store_pdf(session_id, filename, content, doi, url)
        
        return "success", {"db_id": file_id, "source": "download", "local_path": filename}
# Global instance
from app.repositories.document_repository import document_repo
pdf_service = PDFService(document_repo)
