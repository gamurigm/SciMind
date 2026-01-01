import logging
import asyncpg
import json
from typing import Optional, Dict, Any

logger = logging.getLogger("scimind.repositories.document")

class DocumentRepository:
    """
    Repository for storing and retrieving PDFs and other documents from PostgreSQL.
    """
    def __init__(self, pg_url: str):
        self.pg_url = pg_url

    async def _get_conn(self):
        return await asyncpg.connect(self.pg_url)

    async def store_pdf(self, session_id: str, filename: str, content: bytes, doi: str = None, url: str = None) -> int:
        conn = await self._get_conn()
        try:
            row_id = await conn.fetchval("""
                INSERT INTO stored_documents (session_id, filename, file_type, content_binary, doi, source_url, metadata)
                VALUES ($1, $2, 'pdf', $3, $4, $5, '{}'::jsonb)
                RETURNING id
            """, session_id, filename, content, doi, url)
            return row_id
        finally:
            await conn.close()

    async def find_pdf(self, doi: str = None, url: str = None) -> Optional[bytes]:
        conn = await self._get_conn()
        try:
            row = None
            if doi:
                row = await conn.fetchrow("SELECT content_binary FROM stored_documents WHERE doi = $1 LIMIT 1", doi)
            if not row and url:
                row = await conn.fetchrow("SELECT content_binary FROM stored_documents WHERE source_url = $1 LIMIT 1", url)
            return row['content_binary'] if row else None
        finally:
            await conn.close()
# Global instance
import os
document_repo = DocumentRepository(os.getenv("POSTGRES_URL", "postgresql://postgres:postgres@localhost:54320/scimind"))
