import json
import logging
import asyncio
from typing import List, Dict, Any, Optional
import asyncpg
from app.core.interfaces import IVectorRepository

logger = logging.getLogger("scimind.repositories.vector")

class PostgresVectorRepository(IVectorRepository):
    """
    Implementation of IVectorRepository using PostgreSQL and pgvector.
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

    async def search(self, query_vector: List[float], limit: int = 10, metric: str = "cosine") -> List[Dict[str, Any]]:
        pool = await self._get_pool()
        query_vector_str = "[" + ",".join(map(str, query_vector)) + "]"
        
        if metric == "cosine":
            sql = """
                SELECT title, content, metadata,
                       (embedding <=> $1::vector) as distance,
                       1 - (embedding <=> $1::vector) / 2 as similarity
                FROM doc_sections
                ORDER BY distance ASC
                LIMIT $2
            """
        else:
            sql = """
                SELECT title, content, metadata,
                       (embedding <-> $1::vector) as distance
                FROM doc_sections
                ORDER BY distance ASC
                LIMIT $2
            """
            
        async with pool.acquire() as conn:
            rows = await conn.fetch(sql, query_vector_str, limit)
            
        results = []
        for row in rows:
            results.append(dict(row))
        return results

    async def store_segment(self, title: str, content: str, embedding: List[float], metadata: Dict[str, Any]) -> bool:
        pool = await self._get_pool()
        try:
            async with pool.acquire() as conn:
                await conn.execute(
                    "INSERT INTO doc_sections (title, content, embedding, metadata) VALUES ($1, $2, $3::vector, $4)",
                    title, content, embedding, json.dumps(metadata)
                )
            return True
        except Exception as e:
            logger.error(f"Error storing segment: {e}")
            return False
