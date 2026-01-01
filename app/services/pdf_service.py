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

    async def process_paper(self, session_id: str, paper_data: dict) -> Tuple[str, dict]:
        url = paper_data.get("url", "")
        doi = paper_data.get("doi", "") or paper_data.get("externalIds", {}).get("DOI", "")
        title = paper_data.get("title", "document")
        
        # 1. Check Cache
        cached = await self.repo.find_pdf(doi, url)
        if cached: return "success", {"source": "cache"}

        # 2. Download
        content = self._download_direct(url)
        if not content and doi:
            # (SciHub logic simplified here for brevity, but would be a private method)
            pass 
            
        if not content: return "download_failed", {}

        # 3. Store
        filename = "".join(x for x in title if x.isalnum())[:20] + ".pdf"
        file_id = await self.repo.store_pdf(session_id, filename, content, doi, url)
        
        return "success", {"db_id": file_id, "source": "download"}
# Global instance
from app.repositories.document_repository import document_repo
pdf_service = PDFService(document_repo)
