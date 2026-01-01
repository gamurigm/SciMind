import asyncio
from app.services.rag_service import rag_service

async def test_dim():
    text = "test"
    embeddings = await rag_service.get_embeddings([text])
    print(f"Embedding dimension: {len(embeddings[0])}")

if __name__ == "__main__":
    asyncio.run(test_dim())
