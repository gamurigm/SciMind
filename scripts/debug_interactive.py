import asyncio
import os
import sys
from dotenv import load_dotenv

# Ensure we can import from app
sys.path.append(os.getcwd())
load_dotenv()

from app.services.research_service import research_service

async def main():
    print("=== SciMind Interactive Debugger ===")
    
    # 1. INPUTS
    topic = input("Enter Research Topic (e.g., 'Cybersecurity in AI'): ").strip()
    if not topic: topic = "Cybersecurity in AI"
    
    q_str = input("Enter Research Questions (comma separated) [Default: Auto]: ").strip()
    questions = [q.strip() for q in q_str.split(",")] if q_str else ["What are the main threats?"]
    
    print(f"\n--- 1. Creating Protocol: {topic} ---")
    session_id, protocol, status = await research_service.create_protocol(
        research_topic=topic,
        initial_questions=questions
    )
    print(f"Session Created: {session_id} | Status: {status}")
    
    # 2. GENERATE QUERIES
    print(f"\n--- 2. Generating Search Queries ---")
    sources = ["arxiv", "semantic_scholar"]
    queries, terms = await research_service.generate_search_queries(session_id, active_sources=sources)
    print("Generated Queries:")
    for q in queries:
        print(f"[{q['source']}]: {q['query_string']}")

    # 3. EXECUTE SEARCH
    print(f"\n--- 3. Executing Search ---")
    max_res = input("Max results per source [Default 5]: ").strip()
    max_res = int(max_res) if max_res.isdigit() else 5
    
    papers, sources_done = await research_service.execute_search(session_id, sources, max_results=max_res)
    print(f"Found {len(papers)} papers from {sources_done}")
    
    if not papers:
        print("No papers found. Aborting.")
        return

    # 4. GENERATE GRAPH & REPORT
    print(f"\n--- 4. Generating Knowledge Graph & Report (Parallel) ---")
    print("This will trigger Screener -> Graphiti (Parallel) -> Writer (Parallel)")
    print("Watch the logs below for 'INDEXING PAPER' messages occurring in batches.")
    
    try:
        result = await research_service.generate_knowledge_graph(session_id)
        print("\n=== SUCCESS ===")
        print(f"PDF Generated: {result.get('pdf_filename')}")
        print(f"Synthesis: {result.get('result_synthesis')[:200]}...")
    except Exception as e:
        print(f"\n=== FAILURE ===")
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
