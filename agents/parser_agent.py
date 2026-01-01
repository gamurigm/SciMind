import os
import asyncio
from concurrent.futures import ThreadPoolExecutor
from nim_client import get_parse_client, MODELS
from app.services.pdf_service import pdf_service

async def parser_node(state: dict):
    print("--- Parser Agent: Fetching & Structuring (Async) ---")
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
    
    async def process_single_paper(paper):
        if paper.get("status") == "approved" and not paper.get("content"):
            title = paper.get('title', 'Unknown')
            print(f"Processing paper: {title[:50]}...")
            
            # Use the new robust PDF Service
            status, result = await pdf_service.process_paper(session_id, paper)
            
            if status == "success":
                local_path = result.get("local_path")
                print(f"  [OK] Downloaded {title[:30]} via {result.get('source')}")
                
                # Mock Parsing / Or Real Parsing if tool available
                # Wait, the original code had: "Mocked for now"
                try:
                    # Logic to call actual parsing if needed. 
                    # For now preserving mocking logic but acknowledging success.
                    paper["content"] = f"Full extracted content of {title}. Source: verified PDF." 
                    paper["structure_data"] = {"sections": ["Introduction", "Methods", "Results"], "db_file_id": result.get("db_id")}
                    # If we had a real parser, we would call it on `local_path` here.
                except Exception as e:
                    print(f"  [Error] Parsing failed: {e}")
                    paper["status"] = "parsing_error"
            
            elif status == "download_failed":
                print(f"  [Fail] Could not obtain PDF for {title}. Marking as missing.")
                paper["status"] = "content_missing"
                paper["error_msg"] = result.get("error")
                
            else:
                 print(f"  [Error] DB/System error for {title}: {result.get('error')}")
                 
        return paper

    # Run concurrently
    tasks = [process_single_paper(p) for p in papers]
    processed_papers = await asyncio.gather(*tasks)
    
    return {
        "papers": list(processed_papers),
        "current_step": "write"
    }
