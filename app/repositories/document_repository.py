import logging
import asyncio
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
        self.pool: Optional[asyncpg.Pool] = None
        self._pool_lock: Optional[asyncio.Lock] = None

    async def _get_pool(self) -> asyncpg.Pool:
        if self._pool_lock is None:
            self._pool_lock = asyncio.Lock()
            
        async with self._pool_lock:
            if not self.pool:
                self.pool = await asyncpg.create_pool(
                    self.pg_url,
                    min_size=1,
                    max_size=10,
                    command_timeout=60,
                    timeout=20
                )
        return self.pool

    async def store_pdf(self, session_id: str, filename: str, content: bytes, doi: str = None, url: str = None) -> int:
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            row_id = await conn.fetchval("""
                INSERT INTO stored_documents (session_id, filename, file_type, content_binary, doi, source_url, metadata)
                VALUES ($1, $2, 'pdf', $3, $4, $5, '{}'::jsonb)
                RETURNING id
            """, session_id, filename, content, doi, url)
            return row_id

    async def find_pdf(self, doi: str = None, url: str = None) -> Optional[bytes]:
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            row = None
            if doi:
                row = await conn.fetchrow("SELECT content_binary FROM stored_documents WHERE doi = $1 LIMIT 1", doi)
            if not row and url:
                row = await conn.fetchrow("SELECT content_binary FROM stored_documents WHERE source_url = $1 LIMIT 1", url)
            return row['content_binary'] if row else None
# Global instance
import os
document_repo = DocumentRepository(os.getenv("POSTGRES_URL", "postgresql://postgres:postgres@localhost:54320/scimind"))
