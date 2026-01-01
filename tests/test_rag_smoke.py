import asyncio
import sys
from pathlib import Path

# Ensure project root in path for imports
sys.path.append(str(Path(__file__).parent.parent))

from app.services.rag_service import rag_service


def test_rag_service_smoke():
    # Basic smoke checks without calling external APIs
    assert hasattr(rag_service, "get_embeddings"), "rag_service missing get_embeddings"
    assert hasattr(rag_service, "retrieve"), "rag_service missing retrieve"
    assert isinstance(rag_service.model, str) and rag_service.model, "rag_service.model should be a non-empty string"


if __name__ == "__main__":
    # Run as a quick asyncio-aware check (no network calls performed)
    test_rag_service_smoke()
    print("RAG smoke test passed.")
