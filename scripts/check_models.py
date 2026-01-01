import asyncio
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

async def check_model(model):
    client = AsyncOpenAI(
        base_url=os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1"),
        api_key=os.getenv("NVIDIA_API_KEY")
    )
    print(f"Checking {model}...")
    try:
        await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "hi"}],
            max_tokens=5
        )
        print(f"AVAILABLE: {model}")
        return True
    except Exception as e:
        print(f"FAILED: {model} - {e}")
        return False

async def main():
    models = [
        "meta/llama-3.1-8b-instruct",
        "meta/llama-3.1-70b-instruct",
        "nvidia/llama-3.1-nemotron-70b-instruct", # Previously failed, let's re-verify or skip
        "mistralai/mixtral-8x7b-instruct-v0.1",
        "mistralai/mixtral-8x22b-instruct-v0.1",
        "google/gemma-2-9b-it",
        "microsoft/phi-3-medium-128k-instruct",
        "mistralai/devstral-2-123b-instruct-2512",
        "qwen/qwen3-next-80b-a3b-thinking",
        "nvidia/nemotron-3-nano-30b-a3b"
    ]
    
    for m in models:
        await check_model(m)

if __name__ == "__main__":
    asyncio.run(main())
