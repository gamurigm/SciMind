import json
import hashlib
import os
from pathlib import Path
from typing import Any, Optional

CACHE_DIR = Path("cache")

def ensure_cache_dir():
    if not CACHE_DIR.exists():
        CACHE_DIR.mkdir(parents=True, exist_ok=True)

def generate_key(prefix: str, data: Any) -> str:
    """Generate a unique key based on input data."""
    data_str = json.dumps(data, sort_keys=True)
    hash_val = hashlib.md5(data_str.encode()).hexdigest()
    return f"{prefix}_{hash_val}"

def get_cached(prefix: str, data: Any) -> Optional[dict]:
    """Retrieve data from cache if it exists."""
    ensure_cache_dir()
    key = generate_key(prefix, data)
    cache_path = CACHE_DIR / f"{key}.json"
    
    if cache_path.exists():
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None
    return None

def save_to_cache(prefix: str, input_data: Any, result: Any):
    """Save result to cache."""
    ensure_cache_dir()
    key = generate_key(prefix, input_data)
    cache_path = CACHE_DIR / f"{key}.json"
    
    try:
        # If result is a Pydantic model, convert to dict
        if hasattr(result, "model_dump"):
            serializable_result = result.model_dump()
        elif hasattr(result, "dict"):
            serializable_result = result.dict()
        else:
            serializable_result = result
            
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(serializable_result, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error saving to cache: {e}")
