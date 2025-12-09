from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).resolve().parent
SOLUTIONS_DIR = BASE_DIR.parent / "solutions"

# Model names (adjust these if you use different Ollama models)
NORMALIZER_MODEL = "mistral"
CODE_MODEL = "qwen2.5-coder:7b"

# Execution timeout for running generated Python files
DEFAULT_TIMEOUT_SECONDS = 25
