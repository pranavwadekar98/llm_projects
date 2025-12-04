import subprocess
from typing import Tuple
from rich.console import Console
from .safety import is_command_safe

console = Console()

def execute_command(command: str, timeout: int = 15) -> Tuple[int, str, str]:
    """
    Execute command locally via bash -lc with a timeout.
    WARNING: less safe than Docker. Use only after strong safety checks and user confirmation.
    """
    # Final safety gating (in addition to earlier is_command_safe)
    ok, reason = is_command_safe(command)
    if not ok:
        return -1, "", f"Refused local execution: {reason}"

    full_cmd = ["/bin/bash", "-lc", command]
    try:
        proc = subprocess.run(full_cmd, capture_output=True, text=True, timeout=timeout)
        return proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as te:
        return -1, "", f"Local command timed out after {timeout}s: {te}"
    except Exception as e:
        return -2, "", f"Local execution error: {e}"
