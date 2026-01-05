import os
import logging
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from nim_client import MODELS, KEY_GENERAL

logger = logging.getLogger("scimind.core.model_factory")

class ModelFactory:
    """
    Factory Pattern for creating AI Models (NVIDIA NIM).
    Handles monkeypatches and configuration.
    """
    
    @staticmethod
    def get_nvidia_chat(temperature: float = 0.1, model_key: str = "writing") -> ChatNVIDIA:
        """
        Returns a native ChatNVIDIA model with a patch for structured output inclusion.
        """
        api_key = os.getenv("NVIDIA_API_KEY") or os.getenv("NVIDIA_API_KEY_GENERAL") or KEY_GENERAL
        model_name = MODELS.get(model_key, "meta/llama-3.1-405b-instruct")
        
        llm = ChatNVIDIA(
            model=model_name,
            temperature=temperature,
            api_key=api_key,
            max_tokens=4096,
        )
        
        # Patch for LLMGraphTransformer support
        original_with_structured_output = llm.with_structured_output
        
        def patched_with_structured_output(schema, **kwargs):
            should_include_raw = kwargs.pop("include_raw", False)
            runnable = original_with_structured_output(schema, **kwargs)
            if should_include_raw:
                return runnable | (lambda x: {"parsed": x, "raw": None})
            return runnable
        
        object.__setattr__(llm, 'with_structured_output', patched_with_structured_output)
        return llm

    @staticmethod
    def get_graph_transformer():
        """Creates LLMGraphTransformer for scientific papers."""
        from langchain_experimental.graph_transformers import LLMGraphTransformer
        llm = ModelFactory.get_nvidia_chat(temperature=0, model_key="writing")
        
        return LLMGraphTransformer(
            llm=llm,
            allowed_nodes=[
                "Paper", "Author", "Methodology", "Algorithm", "Framework",
                "Finding", "Result", "Metric", "Dataset", "Theory", 
                "Problem", "Limitation", "Category", "Year"
            ],
            allowed_relationships=[
                "AUTHORED_BY", "CO_AUTHORED_WITH", "USES_METHOD", "USES_ALGORITHM",
                "PROPOSES", "ACHIEVES_RESULT", "EVALUATED_ON", "ADDRESSES_PROBLEM",
                "HAS_LIMITATION", "BASED_ON_THEORY", "OUTPERFORMS", "COMPARED_TO",
                "PUBLISHED_IN", "IN_CATEGORY", "CITES", "RELATED_TO",
                "EXTENDS", "VALIDATES", "CONTRADICTS", "IMPLEMENTS", "MEASURED_BY",
                "APPLIES_TO", "MITIGATES", "IDENTIFIES_GAP", "CATEGORIZES", 
                "REVIEWS", "DISCOVERS", "HYPOTHESIZES"
            ],
            node_properties=["description"],
            relationship_properties=True,
        )
