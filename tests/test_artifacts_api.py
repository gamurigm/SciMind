import requests
import json
import uuid
import datetime

BASE_URL = "http://localhost:8000/api"

def test_artifacts_api():
    print("Testing Artifacts API...")
    
    try:
        # 1. Get a session ID
        resp = requests.get(f"{BASE_URL}/sessions")
        sessions = resp.json().get("sessions", [])
        if not sessions:
            print("No sessions available.")
            return
        
        session_id = sessions[0]["session_id"]
        print(f"Using Session: {session_id}")

        # 2. Create an Artifact
        artifact_id = f"art_{uuid.uuid4().hex[:6]}"
        payload = {
            "id": artifact_id,
            "document_id": "doc_test_123",
            "section": "Introduction",
            "original_text": "Este es el texto original.",
            "user_text": "Este es el texto original.",
            "status": "draft",
            "version": 1,
            "history": []
        }
        
        resp = requests.post(f"{BASE_URL}/artifacts/{session_id}", json=payload)
        print(f"Create Artifact: {resp.status_code} - {resp.json()}")

        # 3. List Artifacts
        resp = requests.get(f"{BASE_URL}/artifacts/{session_id}")
        artifacts = resp.json()
        print(f"List Artifacts count: {len(artifacts)}")

        # 4. Update Artifact
        update_payload = {
            "user_text": "Este es el texto editado por el usuario.",
            "status": "approved"
        }
        resp = requests.put(f"{BASE_URL}/artifacts/{session_id}/{artifact_id}", json=update_payload)
        print(f"Update Artifact: {resp.status_code} - {resp.json()}")

        # 5. Verify Update and History
        resp = requests.get(f"{BASE_URL}/artifacts/{session_id}")
        updated_art = [a for a in resp.json() if a["id"] == artifact_id][0]
        print(f"Updated Text: {updated_art['user_text']}")
        print(f"History entries: {len(updated_art['history'])}")
        print(f"Version: {updated_art['version']}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_artifacts_api()
