import logging
import asyncio
import asyncpg
import json
from typing import Optional, Dict, Any

logger = logging.getLogger("scimind.repositories.document")

class DocumentRepository:
    """
    Repository for storing and retrieving PDFs and other documents from PostgreSQL.
    Connection is OPTIONAL - gracefully degrades when database is unavailable.
    """
    def __init__(self, pg_url: str):
        self.pg_url = pg_url
        self.pool: Optional[asyncpg.Pool] = None
        self._pool_lock: Optional[asyncio.Lock] = None
        self._connection_failed = False  # Track if connection already failed
        self._failure_logged = False

    async def _get_pool(self) -> Optional[asyncpg.Pool]:
        """Get connection pool, returns None if database is unavailable."""
        # If we already know connection failed, skip retry
        if self._connection_failed:
            return None
            
        if self._pool_lock is None:
            self._pool_lock = asyncio.Lock()
            
        async with self._pool_lock:
            if not self.pool:
                try:
                    self.pool = await asyncpg.create_pool(
                        self.pg_url,
                        min_size=1,
                        max_size=10,
                        command_timeout=60,
                        timeout=10  # Reduced timeout for faster failure detection
                    )
                except (asyncpg.PostgresError, OSError, TimeoutError, asyncio.TimeoutError) as e:
                    self._connection_failed = True
                    if not self._failure_logged:
                        logger.warning(f"PostgreSQL unavailable, PDF caching disabled: {type(e).__name__}")
                        self._failure_logged = True
                    return None
        return self.pool

    async def store_pdf(self, session_id: str, filename: str, content: bytes, doi: str = None, url: str = None) -> Optional[int]:
        """Store PDF in database. Returns None if database unavailable."""
        try:
            pool = await self._get_pool()
            if not pool:
                return None  # Database unavailable, skip storage
                
            async with pool.acquire() as conn:
                row_id = await conn.fetchval("""
                    INSERT INTO stored_documents (session_id, filename, file_type, content_binary, doi, source_url, metadata)
                    VALUES ($1, $2, 'pdf', $3, $4, $5, '{}'::jsonb)
                    RETURNING id
                """, session_id, filename, content, doi, url)
                return row_id
        except Exception as e:
            logger.debug(f"PDF storage skipped (DB unavailable): {e}")
            return None

    async def find_pdf(self, doi: str = None, url: str = None) -> Optional[bytes]:
        """Find cached PDF. Returns None if not found or database unavailable."""
        try:
            pool = await self._get_pool()
            if not pool:
                return None  # Database unavailable, no cache
                
            async with pool.acquire() as conn:
                row = None
                if doi:
                    row = await conn.fetchrow("SELECT content_binary FROM stored_documents WHERE doi = $1 LIMIT 1", doi)
                if not row and url:
                    row = await conn.fetchrow("SELECT content_binary FROM stored_documents WHERE source_url = $1 LIMIT 1", url)
                return row['content_binary'] if row else None
        except Exception as e:
            logger.debug(f"PDF cache lookup skipped (DB unavailable): {e}")
            return None
            
    def is_available(self) -> bool:
        """Check if database connection is available."""
        return not self._connection_failed and self.pool is not None

# Global instance
import os
document_repo = DocumentRepository(os.getenv("POSTGRES_URL", "postgresql://postgres:postgres@localhost:54320/scimind"))
