import requests
import json
import uuid
import datetime

BASE_URL = "http://localhost:8000/api"

def test_document_endpoints():
    print("Testing Session and Document Endpoints...")
    
    # 1. Create a mock session entry (we do this by manually editing the repo or trigger an agent)
    # Since we don't have a direct 'create session' endpoint that takes full state, 
    # we'll assume there are sessions in data/sessions_backup.json
    
    try:
        resp = requests.get(f"{BASE_URL}/sessions")
        sessions = resp.json().get("sessions", [])
        print(f"Found {len(sessions)} sessions.")
        
        if not sessions:
            print("No sessions found to test with.")
            return

        session_id = sessions[0]["session_id"]
        print(f"Using session: {session_id}")
        
        # 2. Test list documents for session
        resp = requests.get(f"{BASE_URL}/sessions/{session_id}/documents")
        print(f"Documents for session {session_id}: {resp.json()}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_document_endpoints()
