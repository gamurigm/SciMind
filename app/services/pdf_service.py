import os
import logging
import requests
import re
import random
import asyncio
import asyncpg
from typing import Optional, Tuple
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("scimind.services.pdf")

SCIHUB_DOMAINS = [
    "https://sci-hub.se",
    "https://sci-hub.st",
    "https://sci-hub.ru"
]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0.3 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36"
]

class PDFService:
    """
    Manages PDF downloading, validation, and storage.
    Includes fallback logic for SciHub.
    """
    
    def __init__(self):
        self.pg_url = os.getenv("POSTGRES_URL")

    async def _get_db_connection(self):
        return await asyncpg.connect(self.pg_url)

    def _validate_pdf(self, content: bytes) -> bool:
        """Checks magic bytes and minimum size."""
        if len(content) < 5000: # Min 5KB
            logger.warning("PDF validation failed: File too small (<5KB)")
            return False
        
        # Check PDF signature (%PDF-)
        if not content.startswith(b"%PDF-"):
            # Check within first 1024 bytes (some files have garbage at start)
            if b"%PDF-" not in content[:1024]:
                logger.warning("PDF validation failed: Missing %PDF header")
                return False
                
        return True

    def _download_direct(self, url: str) -> Optional[bytes]:
        """Attempts direct download from the URL."""
        try:
            headers = {"User-Agent": random.choice(USER_AGENTS)}
            # 30 second timeout, stream=False to get content
            response = requests.get(url, headers=headers, timeout=30, verify=False)
            if response.status_code == 200:
                if "application/pdf" in response.headers.get("Content-Type", "").lower() or url.endswith(".pdf"):
                    return response.content
                # Sometimes content-type is missing but content is valid
                if self._validate_pdf(response.content):
                    return response.content
            return None
        except Exception as e:
            logger.warning(f"Direct download failed for {url}: {e}")
            return None

    def _download_from_scihub(self, doi: str) -> Optional[bytes]:
        """Attempts to download via SciHub mirrors."""
        clean_doi = doi.replace("https://doi.org/", "").strip()
        
        for domain in SCIHUB_DOMAINS:
            try:
                target_url = f"{domain}/{clean_doi}"
                logger.info(f"Attempting SciHub: {target_url}")
                
                headers = {"User-Agent": random.choice(USER_AGENTS)}
                response = requests.get(target_url, headers=headers, timeout=20, verify=False)
                
                if response.status_code != 200:
                    continue
                
                # Parse HTML to find PDF link
                soup = BeautifulSoup(response.content, "html.parser")
                
                # Look for <embed id="pdf"> or <iframe> or <button onclick>
                pdf_src = None
                
                # Case 1: <embed>
                embed = soup.find("embed", attrs={"type": "application/pdf"})
                if embed and embed.get("src"):
                    pdf_src = embed.get("src")
                
                # Case 2: <iframe>
                if not pdf_src:
                    iframe = soup.find("iframe")
                    if iframe and iframe.get("src") and ".pdf" in iframe.get("src"):
                        pdf_src = iframe.get("src")
                
                # Case 3: Button extraction location.href (heuristic)
                if not pdf_src:
                    buttons = soup.find_all("button")
                    for btn in buttons:
                        onclick = btn.get("onclick", "")
                        if "location.href" in onclick and ".pdf" in onclick:
                            # Extract URL from string
                            match = re.search(r"'(.*?)'", onclick)
                            if match:
                                pdf_src = match.group(1)
                
                if pdf_src:
                    # Fix ScHub relative URLs (some start with //)
                    if pdf_src.startswith("//"):
                        pdf_src = "https:" + pdf_src
                    elif pdf_src.startswith("/"):
                        pdf_src = domain + pdf_src
                        
                    logger.info(f"Found PDF link on SciHub: {pdf_src}")
                    pdf_content = self._download_direct(pdf_src)
                    
                    if pdf_content and self._validate_pdf(pdf_content):
                        logger.info(f"Successfully downloaded from SciHub: {clean_doi}")
                        return pdf_content
                        
            except Exception as e:
                logger.warning(f"SciHub attempt failed on {domain}: {e}")
                
        return None

    async def store_pdf(self, session_id: str, filename: str, content: bytes, doi: str = None, url: str = None) -> int:
        """Stores PDF to Database and returns ID."""
        try:
            conn = await self._get_db_connection()
            try:
                # Upsert based on URL or DOI to avoid duplicates in session?
                # For now simple insert
                row_id = await conn.fetchval("""
                    INSERT INTO stored_documents (session_id, filename, file_type, content_binary, doi, source_url, metadata)
                    VALUES ($1, $2, 'pdf', $3, $4, $5, '{}'::jsonb)
                    RETURNING id
                """, session_id, filename, content, doi, url)
                return row_id
            finally:
                await conn.close()
        except Exception as e:
            logger.error(f"DB Store error: {e}")
            return -1

    async def get_pdf_from_db(self, session_id: str, doi: str = None, url: str = None) -> Optional[bytes]:
        """Tries to retrieve PDF from DB."""
        try:
            conn = await self._get_db_connection()
            row = None
            if doi:
                row = await conn.fetchrow("SELECT content_binary FROM stored_documents WHERE doi = $1 LIMIT 1", doi)
            
            if not row and url:
                row = await conn.fetchrow("SELECT content_binary FROM stored_documents WHERE source_url = $1 LIMIT 1", url)
                
            await conn.close()
            
            if row:
                logger.info("PDF cache hit from DB")
                return row['content_binary']
            return None
        except Exception as e:
            logger.error(f"DB Retrieval error: {e}")
            return None

    async def process_paper(self, session_id: str, paper_data: dict) -> Tuple[str, dict]:
        """
        Main entry point for agents.
        Returns: (status, updated_paper_data)
        Status: 'success', 'download_failed', 'db_error'
        """
        url = paper_data.get("url", "")
        doi = paper_data.get("doi", "") or paper_data.get("externalIds", {}).get("DOI", "")
        title = paper_data.get("title", "document")
        safe_filename = "".join(x for x in title if x.isalnum())[:20] + ".pdf"
        
        # URL Correction Logic
        if "arxiv.org" in url and "/abs/" in url:
            url = url.replace("/abs/", "/pdf/")
            if not url.endswith(".pdf"):
                url += ".pdf"

        # 0. Check DB Cache
        if doi or url:
            cached_content = await self.get_pdf_from_db(session_id, doi, url)
            if cached_content:
                # Write to disk temporarily for parser (legacy support)
                os.makedirs("downloads", exist_ok=True)
                local_path = os.path.join("downloads", safe_filename)
                with open(local_path, "wb") as f:
                    f.write(cached_content)
                return "success", {"local_path": local_path, "source": "cache"}

        content = None
        source_used = "direct"

        # 1. Try Direct
        if url:
            logger.info(f"Trying direct download: {url}")
            content = self._download_direct(url)
        
        # 2. Try SciHub Fallback
        if not content and doi:
            logger.info(f"Direct failed. Trying SciHub for DOI: {doi}")
            content = self._download_from_scihub(doi)
            source_used = "scihub"
            
        if not content:
            logger.error(f"Failed to download paper: {title}")
            return "download_failed", {"error": "Could not retrieve PDF from URL or SciHub"}
            
        # 3. Store in DB
        logger.info(f"Storing {len(content)} bytes to DB...")
        try:
            file_id = await self.store_pdf(session_id, safe_filename, content, doi, url)
            # Write local for compatibility
            os.makedirs("downloads", exist_ok=True)
            local_path = os.path.join("downloads", safe_filename)
            with open(local_path, "wb") as f:
                f.write(content)
            
            return "success", {"local_path": local_path, "db_id": file_id, "source": source_used}
            
        except Exception as e:
            logger.error(f"Failed to save to DB: {e}")
            return "db_error", {"error": str(e)}

# Singleton
pdf_service = PDFService()
