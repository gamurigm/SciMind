import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
NEMOTRON_PARSE_API_KEY = os.getenv("NEMOTRON_PARSE_API_KEY", NVIDIA_API_KEY)
BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")

MODELS = {
    "thinking": os.getenv("MODEL_THINKING", "qwen/qwen3-next-80b-a3b-thinking"),
    "writing": os.getenv("MODEL_WRITING", "mistralai/devstral-2-123b-instruct-2512"),
    "screening": os.getenv("MODEL_SCREENING", "nvidia/nemotron-3-nano-30b-a3b"),
    "parsing": os.getenv("MODEL_PARSING", "nvidia/nemotron-parse"),
}

def get_base_client() -> OpenAI:
    """Returns the default OpenAI client for general NVIDIA NIMs."""
    return OpenAI(
        base_url=BASE_URL,
        api_key=NVIDIA_API_KEY
    )

def get_parse_client() -> OpenAI:
    """Returns the client specifically for Nemotron Parse (different key potentially)."""
    return OpenAI(
        base_url=BASE_URL,
        api_key=NEMOTRON_PARSE_API_KEY
    )
