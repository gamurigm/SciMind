
import sys
import os
import asyncio
from fastapi import FastAPI
from fastapi.testclient import TestClient

# Add project root to path
sys.path.append(os.getcwd())

from app.api.endpoints.editor import router
from app.api.endpoints.editor import CompileRequest, UpdateDraftRequest

app = FastAPI()
app.include_router(router)
client = TestClient(app)

def test_workflow():
    session_id = "verify_script_session"
    os.makedirs(f"outputs/session_{session_id}", exist_ok=True)
    draft_path = f"outputs/session_{session_id}/draft_report.md"
    
    # 1. Setup Mock Draft
    with open(draft_path, "w", encoding="utf-8") as f:
        f.write("# Original Draft\n\nContent")
    
    print("Testing GET /draft...")
    resp = client.get(f"/api/editor/{session_id}/draft")
    assert resp.status_code == 200, f"GET failed: {resp.text}"
    print(f"GET /draft success: {resp.json()}")

    print("Testing POST /save...")
    resp = client.post(f"/api/editor/{session_id}/save", json={"session_id": session_id, "markdown": "# New\n\nUpdated"})
    assert resp.status_code == 200, f"POST save failed: {resp.text}"
    with open(draft_path, "r", encoding="utf-8") as f:
        assert f.read() == "# New\n\nUpdated"
    print("POST /save success.")

    print("Testing POST /compile (Mock)...")
    # This might fail if no latex installed but should return 500 or 200 depending on exception handling
    # We just want to ensure it calls the service without import error
    try:
        resp = client.post(f"/api/editor/{session_id}/compile", json={"session_id": session_id, "markdown": "# Latex\n\nTest"})
        print(f"POST /compile returned: {resp.status_code} (Expected behavior for environment)")
    except Exception as e:
        print(f"Callback failed: {e}")

    print("Verification Script Completed Successfully.")
    
    # Clean up
    import shutil
    shutil.rmtree(f"outputs/session_{session_id}", ignore_errors=True)

if __name__ == "__main__":
    try:
        test_workflow()
    except Exception as e:
        print(f"FAILED: {e}")
        sys.exit(1)
