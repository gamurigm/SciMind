
import requests
import json
import time

API_BASE = "http://localhost:8000"

def test_full_flow():
    # 1. Create protocol
    print("Creating protocol...")
    res = requests.post(f"{API_BASE}/api/protocol", json={
        "research_topic": "Machine Learning in Cybersecurity",
        "initial_questions": ["How is ML used to detect intrusions?"]
    })
    session_id = res.json()["session_id"]
    print(f"Session ID: {session_id}")

    # 2. Generate queries
    print("Generating queries...")
    res = requests.post(f"{API_BASE}/api/generate-search-query", json={
        "session_id": session_id
    })
    queries = res.json()["queries"]
    for q in queries:
        print(f"Source: {q['source']}, Query: {q['query_string']}")

    # 3. Execute search
    print("Executing search...")
    res = requests.post(f"{API_BASE}/api/search", json={
        "session_id": session_id,
        "sources": ["google_scholar", "arxiv", "semantic_scholar"],
        "max_results_per_source": 5
    })
    data = res.json()
    print(f"Found {data['papers_found']} papers")
    for p in data['papers']:
        print(f" - {p['title']}")

if __name__ == "__main__":
    test_full_flow()
