
import requests

API_BASE = "http://localhost:8000"

def test_failure():
    topic = "scddscds"
    res = requests.post(f"{API_BASE}/api/protocol", json={
        "research_topic": topic,
        "initial_questions": ["x"]
    })
    session_id = res.json()["session_id"]
    print(f"Session ID: {session_id}")

    print("Generating queries...")
    res = requests.post(f"{API_BASE}/api/generate-search-query", json={
        "session_id": session_id
    })
    print(f"Status: {res.status_code}")
    print(f"Response: {res.text}")

if __name__ == "__main__":
    test_failure()
