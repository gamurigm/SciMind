import asyncio
import json
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.writer_service import writer_service
from app.schemas import SLRProtocol

async def regenerate(session_id):
    print(f"Regenerating report for session {session_id}...")
    
    # Load session data
    with open("data/sessions_backup.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    
    if session_id not in data:
        print(f"Session {session_id} not found.")
        return

    session = data[session_id]
    
    # Construct state object (mocking what the graph passes)
    class State:
        def __init__(self, d):
            self.__dict__ = d
            
    # Prepare protocol
    protocol_data = session.get("protocol", {})
    # Ensure research_questions is a list of strings or objects as expected
    # The writer service now handles this robustly
    
    state_dict = {
        "papers": session.get("papers", []),
        "query": protocol_data.get("research_topic", ""),
        "protocol": protocol_data,
        "prisma": session.get("prisma", {}),
        "session_id": session_id,
        "graph_session_id": session_id
    }
    
    state = State(state_dict)
    
    try:
        result = await writer_service.generate_report(state)
        print("Generation result:", result.keys())
        if "error" in result:
            print("Error:", result["error"])
        else:
            print("Success! Draft path:", result.get("draft_path"))
    except Exception as e:
        print(f"Exception during generation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(regenerate("slr_9af5059e"))
