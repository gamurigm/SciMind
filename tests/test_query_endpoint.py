
import requests

API_BASE = "http://localhost:8000"

def test_query_gen():
    # 1. Create protocol
    res = requests.post(f"{API_BASE}/api/protocol", json={
        "research_topic": "Test ML",
        "initial_questions": ["What is ML?"]
    })
    session_id = res.json()["session_id"]
    print(f"Session ID: {session_id}")

    # 2. Add criteria (Step 3) - just in case it's needed
    requests.put(f"{API_BASE}/api/protocol/{session_id}/criteria", json={
        "session_id": session_id,
        "inclusion": [{"id": "I1", "description": "test"}],
        "exclusion": [{"id": "E1", "description": "test"}]
    })

    # 3. Generate queries
    print("Generating queries...")
    res = requests.post(f"{API_BASE}/api/generate-search-query", json={
        "session_id": session_id
    })
    print(f"Status: {res.status_code}")
    print(f"Response: {res.text}")

if __name__ == "__main__":
    test_query_gen()
