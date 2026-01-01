# RAG - Pydantic AI

RAG search example. This demo allows you to ask question of the [logfire](https://pydantic.dev/logfire) documentation.

## Demonstrates:
- tools
- agent dependencies
- RAG search

This is done by creating a database containing each section of the markdown documentation, then registering the search tool with the Pydantic AI agent.

## PostgreSQL with pgvector
[PostgreSQL with pgvector](https://github.com/pgvector/pgvector) is used as the search database.

```bash
mkdir postgres-data
docker run --rm \
  -e POSTGRES_PASSWORD=postgres \
  -p 54320:5432 \
  -v `pwd`/postgres-data:/var/lib/postgresql/data \
  pgvector/pgvector:pg17
```

## Example Code

```python
"""RAG example with pydantic-ai — using vector search to augment a chat agent.
"""
from __future__ import annotations as _annotations
import asyncio
import re
import sys
import unicodedata
from contextlib import asynccontextmanager
from dataclasses import dataclass
import asyncpg
import httpx
import logfire
import pydantic_core
from anyio import create_task_group
from openai import AsyncOpenAI
from pydantic import TypeAdapter
from typing_extensions import AsyncGenerator
from pydantic_ai import Agent, RunContext

logfire.configure(send_to_logfire='if-token-present')
logfire.instrument_asyncpg()
logfire.instrument_pydantic_ai()

@dataclass
class Deps:
    openai: AsyncOpenAI
    pool: asyncpg.Pool

agent = Agent('gateway/openai:gpt-5', deps_type=Deps)

@agent.tool
async def retrieve(context: RunContext[Deps], search_query: str) -> str:
    """Retrieve documentation sections based on a search query."""
    with logfire.span('create embedding for {search_query=}', search_query=search_query):
        embedding = await context.deps.openai.embeddings.create(
            input=search_query,
            model='text-embedding-3-small',
        )
        embedding = embedding.data[0].embedding
        embedding_json = pydantic_core.to_json(embedding).decode()
        rows = await context.deps.pool.fetch(
            'SELECT url, title, content FROM doc_sections ORDER BY embedding <-> $1 LIMIT 8',
            embedding_json,
        )
        return '\n\n'.join(
            f'# {row["title"]}\nDocumentation URL:{row["url"]}\n\n{row["content"]}\n'
            for row in rows
        )
```
