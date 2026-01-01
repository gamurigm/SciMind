import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY_MINIMAX")
)

try:
    print("Testing Minimax-M2 model...")
    response = client.chat.completions.create(
        model="minimaxai/minimax-m2",
        messages=[{"role": "user", "content": "Hello"}],
        max_tokens=10
    )
    print(f"Success! Response: {response.choices[0].message.content}")
except Exception as e:
    print(f"Error testing Minimax-M2: {e}")
