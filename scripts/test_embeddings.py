import asyncio
import os
from app.services.rag_service import rag_service
from dotenv import load_dotenv

load_dotenv()

async def test_embed():
    print("Testing embeddings via NVIDIA NIM...")
    try:
        res = await rag_service.get_embeddings(["Hello world"])
        print(f"Embedding success! Vector size: {len(res[0])}")
    except Exception as e:
        print(f"Embedding failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_embed())
