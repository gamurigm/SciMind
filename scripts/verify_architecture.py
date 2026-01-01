import asyncio
import os
import json
from app.services.research_service import research_service
from app.repositories.session_repository import session_repo

async def verify_refactoring():
    print("=== SciMind Architectural Verification (Dry Run) ===")
    
    # 1. Test Repository
    print("\n1. Testing Repository...")
    test_sid = "test_repo_session"
    test_data = {"protocol": {"research_topic": "AI in refactoring"}, "papers": [], "step": "test"}
    session_repo.save(test_sid, test_data)
    
    loaded = session_repo.get_by_id(test_sid)
    if loaded and loaded["protocol"]["research_topic"] == "AI in refactoring":
        print("[OK] Repository save/load: SUCCESS")
    else:
        print("[ERR] Repository save/load: FAILED")
    
    # 2. Test Service Layer (Protocol Creation)
    print("\n2. Testing Service Layer...")
    try:
        sid, protocol, status = await research_service.create_protocol(
            research_topic="Design Patterns in Python",
            initial_questions=["What are common patterns?", "How to implement Factory?"],
            research_title="Verification SLR"
        )
        print(f"[OK] Service protocol creation: SUCCESS (ID: {sid}, Status: {status})")
    except Exception as e:
        print(f"[ERR] Service protocol creation: FAILED ({e})")

    # 3. Test Factory Pattern (Internal check)
    print("\n3. Testing Model Factory...")
    try:
        from nim_client import ModelClientFactory
        client = ModelClientFactory.create_async_client("writing")
        print(f"[OK] Model Factory client creation: SUCCESS ({type(client).__name__})")
        if client.api_key:
            print("[OK] API Key inheritance: SUCCESS")
    except Exception as e:
        print(f"[ERR] Model Factory: FAILED ({e})")

    # Cleanup
    session_repo.delete(test_sid)
    session_repo.delete(sid)
    print("\n=== Verification Completed ===")

if __name__ == "__main__":
    asyncio.run(verify_refactoring())
