import asyncio
import os
import sys

# Add current directory to path
sys.path.append(os.getcwd())

from app.services.research_service import research_service
from app.api.endpoints.search import SearchRequest
from dotenv import load_dotenv

load_dotenv()

async def test_search():
    # We need a session first
    sid, protocol, status = await research_service.create_protocol("Climate Change and Renewable Energy", ["What are the impacts of renewable energy on climate change?"])
    print(f"Session created: {sid}")
    
    # Generate queries first (search needs them)
    queries, terms = await research_service.generate_search_queries(sid, ["arxiv"])
    print(f"Generated queries: {queries}")
    print(f"Terms: {terms}")
    
    print("Executing search on arxiv...")
    try:
        papers, sources = await research_service.execute_search(sid, ["arxiv"], max_results=2)
        print(f"Succesfully found {len(papers)} papers from {sources}")
        if not papers:
            # Check the protocol in session
            session = research_service.get_session_state(sid)
            print(f"Session Protocol Search Strategy: {session['protocol'].get('search_strategy')}")
    except Exception as e:
        print(f"Search failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_search())
