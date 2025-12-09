import os
import re
import subprocess
from datetime import datetime
from typing import Tuple

from .config import SOLUTIONS_DIR, DEFAULT_TIMEOUT_SECONDS

def ensure_solutions_dir():
    os.makedirs(SOLUTIONS_DIR, exist_ok=True)

def make_solution_filename(title_hint: str) -> str:
    safe_hint = re.sub(r"[^a-zA-Z0-9]+", "_", title_hint).strip("_").lower()
    if not safe_hint:
        safe_hint = "solution"
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"{ts}_{safe_hint}.py"
    return str(SOLUTIONS_DIR / fname)

def save_code_to_file(code: str, path: str):
    with open(path, "w", encoding="utf-8") as f:
        f.write(code)

def run_python_file(path: str, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> Tuple[int, str, str]:
    cmd = ["python", path]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as te:
        return -1, "", f"Execution timed out after {timeout}s: {te}"
    except Exception as e:
        return -2, "", f"Execution error: {e}"
