import asyncio
import time
import sys
import os
from unittest.mock import MagicMock, AsyncMock

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Mock dependencies BEFORE importing agent
sys.modules["app.services.graph_service"] = MagicMock()
sys.modules["app.repositories.graph_repository"] = MagicMock()
sys.modules["app.utils.workflow_timing"] = MagicMock()

# Mock the specific service instance used in the agent
from app.services.graph_service import graph_service
# We need to mock the async method
async def mock_process_paper(paper, session_id):
    print(f"Start processing {paper['title']}...")
    await asyncio.sleep(1.0) # Simulate work
    print(f"Finished {paper['title']}")
    return True

graph_service.process_paper = mock_process_paper
graph_service.finalize_session = AsyncMock()

# Now import the agent under test
from agents.graph_agent import graph_node

async def main():
    print("--- Starting Parallel Verification ---")
    
    # Create 10 dummy papers
    papers = [{"title": f"Paper {i}", "status": "approved", "abstract": "content"} for i in range(10)]
    
    state = {
        "papers": papers,
        "graph_session_id": "test_session",
        "reasoning_traces": []
    }
    
    t0 = time.perf_counter()
    result = await graph_node(state)
    dt = time.perf_counter() - t0
    
    print(f"\nTotal Time: {dt:.2f} seconds")
    print(f"Papers Processed: {len(papers)}")
    
    if dt < 2.0:
        print("\n✅ SUCCESS: Execution was PARALLEL (took ~1s for 10x 1s tasks)")
    else:
        print("\n❌ FAILURE: Execution was SEQUENTIAL (took >2s)")

if __name__ == "__main__":
    asyncio.run(main())
