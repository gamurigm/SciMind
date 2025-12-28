import os
from pathlib import Path
from openai import OpenAI, AsyncOpenAI
from dotenv import load_dotenv

# Load .env from the SciMind package directory
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    load_dotenv(env_path)
else:
    # Fallback: try current directory
    load_dotenv()

# Default NVIDIA API key (from user's apisRAwtxtfile.txt)
DEFAULT_NVIDIA_KEY = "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"

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", DEFAULT_NVIDIA_KEY)
NEMOTRON_PARSE_API_KEY = os.getenv("NEMOTRON_PARSE_API_KEY", NVIDIA_API_KEY)
BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")

MODELS = {
    "thinking": os.getenv("MODEL_THINKING", "qwen/qwen3-next-80b-a3b-thinking"),
    "writing": os.getenv("MODEL_WRITING", "mistralai/devstral-2-123b-instruct-2512"),
    "screening": os.getenv("MODEL_SCREENING", "nvidia/nemotron-3-nano-30b-a3b"),
    "parsing": os.getenv("MODEL_PARSING", "nvidia/nemotron-parse"),
}

def get_base_client() -> OpenAI:
    """Returns the synchronous OpenAI client."""
    return OpenAI(base_url=BASE_URL, api_key=NVIDIA_API_KEY)

def get_async_client() -> AsyncOpenAI:
    """Returns the ASYNC OpenAI client."""
    return AsyncOpenAI(base_url=BASE_URL, api_key=NVIDIA_API_KEY)

def get_parse_client() -> OpenAI:
    """Returns the synchronous parse client."""
    return OpenAI(base_url=BASE_URL, api_key=NEMOTRON_PARSE_API_KEY)
