from langchain_community.llms import Ollama
from .config import NORMALIZER_MODEL, CODE_MODEL

def get_normalizer_llm():
    """
    Model A: problem normalizer.
    Uses a general model (e.g., mistral via Ollama) to canonicalize the problem.
    """
    try:
        # format="json" encourages JSON output
        return Ollama(model=NORMALIZER_MODEL, temperature=0, format="json")
    except TypeError:
        # fallback if older wrapper doesn't support temperature
        return Ollama(model=NORMALIZER_MODEL, format="json")

def get_code_llm():
    """
    Model B: code generator (e.g., qwen2.5-coder).
    """
    try:
        return Ollama(model=CODE_MODEL, temperature=0)
    except TypeError:
        return Ollama(model=CODE_MODEL)
