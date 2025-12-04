import regex as re

# Whitelist of safe commands
ALLOWED_BINS = {"ls", "find", "grep", "cat", "du", "wc", "sort", "head", "tail", "python", "pip", "npm"}

# Blacklist of dangerous patterns
FORBIDDEN_PATTERNS = [
    r"\brm\b", r"\bsudo\b", r"\bmv\b", r"\bdd\b", r":\(\)", r"chmod\b", r"curl\s*\|", r">/dev", r"mkfs", r"shutdown\b"
]

def is_command_safe(cmd: str) -> (bool, str):
    """
    Check if a command is safe to execute based on a whitelist of binaries
    and a blacklist of patterns.
    """
    if not cmd:
        return False, "Command is empty."
        
    # Quick forbidden checks
    lower = cmd.lower()
    for patt in FORBIDDEN_PATTERNS:
        if re.search(patt, lower):
            return False, f"Forbidden pattern matched: {patt}"
            
    # Check first token is an allowed binary (basic)
    try:
        first_token = cmd.strip().split()[0]
        # Strip potential path like /usr/bin/ls -> get ls
        bin_name = first_token.split("/")[-1]
        
        if bin_name not in ALLOWED_BINS:
            return False, f"Binary '{bin_name}' not in whitelist. Allowed: {ALLOWED_BINS}"
            
    except IndexError:
        return False, "Command is empty or malformed."

    return True, "Command appears safe under simple whitelist policy."