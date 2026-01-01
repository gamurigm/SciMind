import asyncio
import os
from dotenv import load_dotenv
from graphiti_core.llm_client import OpenAIClient, LLMConfig
from graphiti_core.embedder import OpenAIEmbedder, OpenAIEmbedderConfig

load_dotenv()

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
MODEL_CHOICE = os.getenv("MODEL_CHOICE", "meta/llama-3.1-8b-instruct") # Using what's in .env

async def test_llm():
    print(f"\n--- Testing LLM Client ---")
    print(f"URL: {NVIDIA_BASE_URL}")
    print(f"Model: {MODEL_CHOICE}")
    
    config = LLMConfig(
        api_key=NVIDIA_API_KEY,
        base_url=NVIDIA_BASE_URL,
        model=MODEL_CHOICE,
    )
    client = OpenAIClient(config=config)
    
    try:
        response = await client.generate_response("Hello, are you there?")
        print(f"LLM Success: {response[:50]}...")
    except Exception as e:
        print(f"LLM Failed: {e}")

async def test_embedder():
    print(f"\n--- Testing Embedder Client ---")
    model = "nvidia/nv-embedqa-e5-v5"
    print(f"URL: {NVIDIA_BASE_URL}")
    print(f"Model: {model}")
    
    config = OpenAIEmbedderConfig(
        api_key=NVIDIA_API_KEY,
        base_url=NVIDIA_BASE_URL,
        embedding_model=model
    )
    client = OpenAIEmbedder(config=config)
    
    try:
        # Based on dir() output, it seems to have 'create' instead of 'embed' (?)
        # But wait, EmbedderClient (Protocol) usually has embed. 
        # OpenAIEmbedder might implement it differently or I need to check the source via inspection.
        # Let's try 'create' if that's what dir says.
        response = await client.create("Test sentence")
        print(f"Embedder Success. Response type: {type(response)}")
    except Exception as e:
        print(f"Embedder Failed: {e}")

async def main():
    await test_llm()
    await test_embedder()

if __name__ == "__main__":
    asyncio.run(main())
