import asyncio
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

async def test_embedding():
    load_dotenv()
    client = AsyncOpenAI(
        base_url=os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1"),
        api_key=os.getenv("NVIDIA_API_KEY")
    )
    
    model = "nvidia/nv-embedqa-e5-v5"
    print(f"Testing embedding model: {model}")
    try:
        response = await client.embeddings.create(
            model=model,
            input="test sentence",
            encoding_format="float"
        )
        print(f"Success! Embedding length: {len(response.data[0].embedding)}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_embedding())
