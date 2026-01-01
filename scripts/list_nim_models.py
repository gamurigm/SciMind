import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def list_models():
    api_key = os.getenv("NVIDIA_API_KEY_NEMOTRON")
    base_url = "https://integrate.api.nvidia.com/v1"
    
    print(f"Listing models for API Key (NEMOTRON)...")
    
    client = OpenAI(base_url=base_url, api_key=api_key)
    
    try:
        models = client.models.list()
        print("\nAvailable Models:")
        for model in models:
            if "minimax" in model.id.lower():
                print(f"- {model.id} (MATCH)")
            else:
                print(f"- {model.id}")
    except Exception as e:
        print(f"Error listing models: {e}")

if __name__ == "__main__":
    list_models()
