import asyncio
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from app.services.rag_service import rag_service

async def test_embeddings():
    print("Testing NVIDIA NIM Embeddings...")
    texts = ["Artificial Intelligence in Cybersecurity", "Machine Learning for Malware Detection"]
    try:
        embeddings = await rag_service.get_embeddings(texts)
        print(f"Successfully generated {len(embeddings)} embeddings.")
        print(f"First embedding dimensions: {len(embeddings[0])}")
        print(f"Sample values: {embeddings[0][:5]}")
    except Exception as e:
        print(f"Error: {e}")

async def test_retrieve():
    print("\nTesting Retrieval Placeholder...")
    try:
        results = await rag_service.retrieve("quantum computing", "test_session")
        print(f"Results: {results}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_embeddings())
    asyncio.run(test_retrieve())
