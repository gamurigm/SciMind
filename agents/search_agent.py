import asyncio
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from concurrent.futures import ThreadPoolExecutor
import logging
import time
from datetime import datetime, timezone

from search_adapters.arxiv_adapter import ArxivAdapter
from search_adapters.google_scholar_adapter import GoogleScholarAdapter
from search_adapters.semantic_scholar_adapter import SemanticScholarAdapter
from search_adapters.scopus_adapter import ScopusAdapter
from app.schemas import Paper, SearchSource, PaperStatus
from app.utils.workflow_timing import merge_timings

try:
    import logfire
except Exception:  # pragma: no cover
    logfire = None

logger = logging.getLogger("scimind")

async def search_node(state: Any) -> Dict[str, Any]:
    """
    Executes search across multiple academic sources based on the protocol.
    """
    print("--- Search Agent: Multi-Source Search ---")

    phase = "search"
    started_at = datetime.now(timezone.utc).isoformat()
    t0 = time.perf_counter()
    
    # Extract data from state (handles both dict and ResearchState)
    if isinstance(state, dict):
        protocol_dict = state.get("protocol", {})
        existing_papers_raw = state.get("papers", [])
        # Fallback for legacy state
        sub_questions = state.get("sub_questions", [])
        topic = state.get("query", protocol_dict.get("research_topic", ""))
    else:
        protocol = state.protocol
        existing_papers_raw = state.papers
        sub_questions = state.sub_questions
        topic = protocol.research_topic
        protocol_dict = protocol.model_dump()

    # Skip if we already have papers
    if existing_papers_raw and len(existing_papers_raw) > 0:
        print(f"Skipping search, using {len(existing_papers_raw)} existing papers.")
        
        # Still need to update PRISMA for consistency
        unique_papers_count = len(existing_papers_raw)
        
        if isinstance(state, dict):
            current_prisma = state.get("prisma", {})
        else:
            current_prisma = state.prisma.model_dump() if hasattr(state.prisma, "model_dump") else state.prisma

        if isinstance(current_prisma, dict):
            # If we skip search, we assume identification and screening are at least the current papers count
            if not current_prisma.get("identification") or current_prisma["identification"].get("count", 0) == 0:
                current_prisma["identification"] = {"name": "Identification", "count": unique_papers_count}
                current_prisma["screening"] = {"name": "Screening", "count": unique_papers_count}

        ended_at = datetime.now(timezone.utc).isoformat()
        dt = round(time.perf_counter() - t0, 6)

        timings_existing = (state.get("timings", {}) if isinstance(state, dict) else getattr(state, "timings", {})) or {}
        timings = merge_timings(
            timings_existing,
            {
                "phases": {
                    phase: {
                        "started_at": started_at,
                        "ended_at": ended_at,
                        "seconds": dt,
                        "skipped": True,
                        "papers_existing": unique_papers_count,
                    }
                }
            },
        )

        return {
            "papers": existing_papers_raw,
            "prisma": current_prisma,
            "current_step": "screen",
            "timings": timings
        }

    # Resolve active sources and queries
    search_strategy = protocol_dict.get("search_strategy", {})
    source_queries = {q.get("source"): q.get("query_string") for q in search_strategy.get("source_queries", [])}
    
    # Active sources from protocol or default
    active_sources = protocol_dict.get("active_sources", [SearchSource.ARXIV, SearchSource.SEMANTIC_SCHOLAR])
    
    # Convert string sources to SearchSource enum if needed
    source_enums = []
    for s in active_sources:
        if isinstance(s, str):
            try:
                source_enums.append(SearchSource(s))
            except ValueError:
                continue
        else:
            source_enums.append(s)

    all_found_papers = []
    
    async def run_search(source: SearchSource, query: str):
        try:
            print(f"Searching {source.value} with query: {query}")
            if source == SearchSource.ARXIV:
                adapter = ArxivAdapter()
            elif source == SearchSource.SEMANTIC_SCHOLAR:
                adapter = SemanticScholarAdapter()
            elif source == SearchSource.GOOGLE_SCHOLAR:
                adapter = GoogleScholarAdapter()
            elif source == SearchSource.SCOPUS:
                adapter = ScopusAdapter()
            else:
                return []
                
            return await adapter.search(
                query=query,
                max_results=10,
                date_range=tuple(protocol_dict.get("date_range", [2015, 2025]))
            )
        except Exception as e:
            print(f"Error searching {source.value}: {e}")
            return []

    # Prepare search tasks
    tasks = []
    for source in source_enums:
        # Priority: Specific query for source -> Manual topic
        query = source_queries.get(source.value) or topic
        if query:
            tasks.append(run_search(source, query))

    if not tasks and topic:
        # Fallback: search everything with topic if no source-specific tasks
        for source in [SearchSource.ARXIV, SearchSource.SEMANTIC_SCHOLAR]:
            tasks.append(run_search(source, topic))

    if tasks:
        if logfire:
            with logfire.span("workflow.phase", phase=phase):
                results_list = await asyncio.gather(*tasks)
        else:
            results_list = await asyncio.gather(*tasks)

        for papers in results_list:
            all_found_papers.extend(papers)

    # Remove duplicates by title (case insensitive)
    seen_titles = set()
    unique_papers = []
    for p in all_found_papers:
        title_lower = p.title.lower().strip()
        if title_lower not in seen_titles:
            seen_titles.add(title_lower)
            unique_papers.append(p)

    print(f"Found {len(unique_papers)} unique papers total.")
    
    # Update PRISMA state
    if isinstance(state, dict):
        current_prisma = state.get("prisma", {})
    else:
        current_prisma = state.prisma.model_dump() if hasattr(state.prisma, "model_dump") else state.prisma

    # If it's a dict, we update it
    if isinstance(current_prisma, dict):
        current_prisma["identification"] = {"name": "Identification", "count": len(all_found_papers)}
        current_prisma["duplicates_removed"] = {"name": "Duplicates Removed", "count": len(all_found_papers) - len(unique_papers)}
        current_prisma["screening"] = {"name": "Screening", "count": len(unique_papers)}

    # Merge with existing
    # Convert to dicts for state compatibility
    final_papers = [p.model_dump() if not isinstance(p, dict) else p for p in unique_papers]
    
    ended_at = datetime.now(timezone.utc).isoformat()
    dt = round(time.perf_counter() - t0, 6)
    timings_existing = (state.get("timings", {}) if isinstance(state, dict) else getattr(state, "timings", {})) or {}
    timings = merge_timings(
        timings_existing,
        {
            "phases": {
                phase: {
                    "started_at": started_at,
                    "ended_at": ended_at,
                    "seconds": dt,
                    "papers_found": len(all_found_papers),
                    "papers_unique": len(unique_papers),
                    "sources": [s.value if hasattr(s, "value") else str(s) for s in source_enums],
                }
            }
        },
    )

    return {
        "papers": final_papers,
        "prisma": current_prisma,
        "current_step": "screen",
        "timings": timings
    }
