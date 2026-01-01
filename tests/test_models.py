import asyncio
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

async def test_specific_model(model_name):
    load_dotenv()
    client = AsyncOpenAI(
        base_url=os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1"),
        api_key=os.getenv("NVIDIA_API_KEY")
    )
    
    print(f"Testing model: {model_name}")
    try:
        response = await client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": "test"}],
            max_tokens=5
        )
        print(f"Success! Response: {response.choices[0].message.content}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    models = [
        "qwen/qwen3-next-80b-a3b-thinking",
        "nvidia/nemotron-3-nano-30b-a3b",
        "mistralai/devstral-2-123b-instruct-2512"
    ]
    for model in models:
        asyncio.run(test_specific_model(model))
