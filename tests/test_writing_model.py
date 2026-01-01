import asyncio
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv
from pathlib import Path

env_path = Path(".env")
load_dotenv(env_path)

async def test_writing_model():
    client = AsyncOpenAI(
        base_url=os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1"),
        api_key=os.getenv("NVIDIA_API_KEY")
    )
    
    model = os.getenv("MODEL_WRITING", "mistralai/devstral-2-123b-instruct-2512")
    print(f"Testing model: {model} with base_url: {client.base_url}")
    
    try:
        response = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Hello, are you there?"}],
            max_tokens=20
        )
        print("Success!")
        print(response.choices[0].message.content)
    except Exception as e:
        print(f"Caught Exception: {type(e).__name__}: {e}")

if __name__ == "__main__":
    asyncio.run(test_writing_model())
