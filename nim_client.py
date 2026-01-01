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

# Base URL for NVIDIA hosted inference
BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")

# Specific Keys for each category
KEY_GENERAL = os.getenv("NVIDIA_API_KEY_GENERAL")
KEY_QWEN = os.getenv("NVIDIA_API_KEY_QWEN", KEY_GENERAL)
KEY_NEMOTRON = os.getenv("NVIDIA_API_KEY_NEMOTRON", KEY_GENERAL)
KEY_MINIMAX = os.getenv("NVIDIA_API_KEY_MINIMAX", KEY_GENERAL)

# Re-exporting for compatibility with existing agents (defaulting to General)
NVIDIA_API_KEY = KEY_GENERAL
NEMOTRON_PARSE_API_KEY = KEY_NEMOTRON

MODELS = {
    "thinking": os.getenv("MODEL_THINKING", "qwen/qwen3-next-80b-a3b-thinking"),
    "writing": os.getenv("MODEL_WRITING", "meta/llama-3.1-405b-instruct"),
    "screening": os.getenv("MODEL_SCREENING", "nvidia/nemotron-3-nano-30b-a3b"),
    "parsing": os.getenv("MODEL_PARSING", "nvidia/nemotron-parse"),
    "minimax": "minimaxai/minimax-m2",
    "embedding": os.getenv("MODEL_EMBEDDING", "nvidia/llama-3.2-nemoretriever-300m-embed-v2"),
}

class ModelClientFactory:
    """
    Factory Pattern for AI clients.
    Centralizes the logic for selecting API keys and base URLs.
    """
    
    @staticmethod
    def _get_api_key(model_type: str) -> str:
        if model_type == "thinking":
            return KEY_QWEN
        elif model_type in ["screening", "parsing", "embedding"]:
            return KEY_NEMOTRON
        elif model_type == "minimax":
            return KEY_MINIMAX
        return KEY_GENERAL

    @classmethod
    def create_async_client(cls, model_type: str = "writing") -> AsyncOpenAI:
        return AsyncOpenAI(
            base_url=BASE_URL, 
            api_key=cls._get_api_key(model_type)
        )

    @classmethod
    def create_sync_client(cls, model_type: str = "writing") -> OpenAI:
        return OpenAI(
            base_url=BASE_URL, 
            api_key=cls._get_api_key(model_type)
        )

def get_async_client(model_type: str = "writing") -> AsyncOpenAI:
    """Wrapper for backward compatibility."""
    return ModelClientFactory.create_async_client(model_type)

def get_base_client(model_type: str = "writing") -> OpenAI:
    """Wrapper for backward compatibility."""
    return ModelClientFactory.create_sync_client(model_type)

def get_parse_client() -> OpenAI:
    """Specialized client for parsing."""
    return ModelClientFactory.create_sync_client("parsing")
