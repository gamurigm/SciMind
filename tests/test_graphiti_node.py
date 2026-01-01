import asyncio
import os
from dotenv import load_dotenv
from agents.graph_agent import graph_node
from schemas import Paper

async def test_graph_node():
    load_dotenv()
    
    # Mock state
    state = {
        "papers": [
            {
                "id": "paper1",
                "title": "Deep Learning for IoT Security",
                "abstract": "This paper explores the use of deep learning models to secure IoT devices against cyber attacks.",
                "authors": ["John Doe"],
                "year": 2023,
                "status": "approved",
                "content": "Full content of the paper regarding deep learning and IoT security..."
            }
        ],
        "graph_session_id": "test_session_123",
        "reasoning_traces": []
    }
    
    print("Testing graph_node...")
    result = await graph_node(state)
    print("\nResult:")
    print(result)

if __name__ == "__main__":
    asyncio.run(test_graph_node())
