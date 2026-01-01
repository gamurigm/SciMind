from typing import Any, Optional
import asyncio
from pydantic import BaseModel


class _ShimResult:
    def __init__(self, output: Any):
        self.output = output


class Agent:
    def __init__(self, model: Any, output_type: Optional[type] = None, system_prompt: Optional[str] = None, deps_type: Optional[type] = None):
        self.model = model
        self.output_type = output_type
        self.system_prompt = system_prompt

    async def run(self, prompt: str) -> _ShimResult:
        if self.output_type and isinstance(self.output_type, type) and issubclass(self.output_type, BaseModel):
            try:
                placeholder = self.output_type.model_validate({}) if hasattr(self.output_type, 'model_validate') else self.output_type()
            except Exception:
                placeholder = self.output_type()
            return _ShimResult(placeholder)
        return _ShimResult(prompt)

    def run_sync(self, prompt: str) -> _ShimResult:
        return asyncio.get_event_loop().run_until_complete(self.run(prompt))


class OpenAIModel:
    def __init__(self, model_name: str, provider: Any = None):
        self.model_name = model_name
        self.provider = provider


class OpenAIProvider:
    def __init__(self, base_url: str = None, api_key: str = None):
        self.base_url = base_url
        self.api_key = api_key
