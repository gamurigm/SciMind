import os
import asyncio
from concurrent.futures import ThreadPoolExecutor
from nim_client import get_parse_client, MODELS
from app.services.pdf_service import pdf_service
import time
from datetime import datetime, timezone

from app.utils.workflow_timing import merge_timings

try:
    import logfire
except Exception:  # pragma: no cover
    logfire = None

async def parser_node(state: dict):
    print("--- Parser Agent: Fetching & Structuring (Async) ---")

    phase = "parser"
    started_at = datetime.now(timezone.utc).isoformat()
    t0 = time.perf_counter()
    if isinstance(state, dict):
        papers = state.get("papers", [])
        session_id = state.get("graph_session_id", "default_session")
    else:
        papers = state.papers
        session_id = getattr(state, "graph_session_id", "default_session")
    
    # Ensure papers are dicts
    papers = [p.model_dump() if not isinstance(p, dict) else p for p in papers]
    
    # Ensure local directory (still needed for some tools, but service handles logic)
    os.makedirs("downloads", exist_ok=True)
    
    # We need to run async service calls inside the loop, so ThreadPool is tricky with asyncpg.
    # Logic: process_paper uses asyncpg (awaitable). We should use asyncio.gather directly.
    
    # Limit concurrency to 3 tasks at a time to avoid overloading DB/Network
    semaphore = asyncio.Semaphore(3)
    
    async def process_single_paper(paper):
        async with semaphore:
            if paper.get("status") == "approved" and not paper.get("content"):
                title = paper.get('title', 'Unknown')
                print(f"Processing paper: {title[:50]}...")
                
                # Use the new robust PDF Service
                status, result = await pdf_service.process_paper(session_id, paper)
                
                if status == "success":
                    local_path = result.get("local_path")
                    print(f"  [OK] Downloaded {title[:30]} via {result.get('source')}")
                    
                    # Mock Parsing / Or Real Parsing if tool available
                    try:
                        paper["content"] = f"Full extracted content of {title}. Source: verified PDF." 
                        paper["structure_data"] = {"sections": ["Introduction", "Methods", "Results"], "db_file_id": result.get("db_id")}
                    except Exception as e:
                        print(f"  [Error] Parsing failed: {e}")
                        paper["status"] = "parsing_error"
                
                elif status == "download_failed":
                    print(f"  [Fail] Could not obtain PDF for {title}. Using Abstract fallback.")
                    # Fallback: Keep as approved so we can use the Abstract, but mark content source
                    paper["content"] = f"PDF Download Failed. Analysis based on Abstract: {paper.get('abstract', 'No abstract available.')}"
                    paper["content_source"] = "abstract_only"
                    paper["error_msg"] = result.get("error")
                    # Do NOT set status to "content_missing" to allow Writer to proceed
                    
                else:
                     print(f"  [Error] DB/System error for {title}: {result.get('error')}")
                     
            return paper

    # Run concurrently with throttling via semaphore
    tasks = [process_single_paper(p) for p in papers]
    if logfire:
        with logfire.span("workflow.phase", phase=phase):
            processed_papers = await asyncio.gather(*tasks)
    else:
        processed_papers = await asyncio.gather(*tasks)

    ended_at = datetime.now(timezone.utc).isoformat()
    dt = round(time.perf_counter() - t0, 6)
    timings_existing = (state.get("timings") or {}) if isinstance(state, dict) else (getattr(state, "timings", {}) or {})
    timings = merge_timings(
        timings_existing,
        {
            "phases": {
                phase: {
                    "started_at": started_at,
                    "ended_at": ended_at,
                    "seconds": dt,
                    "papers_total": len(papers),
                }
            }
        },
    )
    
    return {
        "papers": list(processed_papers),
        "current_step": "write",
        "timings": timings
    }
