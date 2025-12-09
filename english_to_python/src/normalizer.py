import json
import textwrap
import re
from typing import Dict, Any

from langchain import LLMChain, PromptTemplate

from .llm_models import get_normalizer_llm
from .ui import console

SCHEMA_TEXT = """
{
  "title": "short descriptive title",
  "difficulty": "easy | medium | hard",
  "function_name": "snake_case_name",
  "arguments": [
    {"name": "arg_name", "type": "Python type", "description": "meaning of argument"}
  ],
  "return_type": "Python type",
  "description": "full problem description in your own words",
  "constraints": [
    "human readable constraints, one per item"
  ],
  "examples": [
    {
      "input": { "arg1": value, "arg2": value, ... },
      "output": value,
      "explanation": "why this output is correct"
    }
  ],
  "hidden_tests": [
    {
      "input": { "arg1": value, "arg2": value, ... },
      "output": value
    }
  ]
}
"""

SAFE_SCHEMA_TEXT = SCHEMA_TEXT.replace("{", "{{").replace("}", "}}")

NORMALIZER_PROMPT = f"""
You are a problem normalizer for coding challenges.

Convert the user's problem description into a strict JSON object
with this schema:

{SAFE_SCHEMA_TEXT}
STRICT JSON RULES:
- Output MUST be valid JSON (RFC 8259).
- Use double quotes for all property names and all string values.
- Do NOT use trailing commas after the last item in an object or array.
- Do NOT include comments of any kind.
- Do NOT include any text before or after the JSON.
- Do NOT wrap the JSON in markdown fences.

Content rules:
- Use Python-like types in the strings: "int", "float", "bool", "str", "List[int]", "List[str]", "Dict[str, int]", etc.
- Make at least 2 "examples" and 3 "hidden_tests" when reasonable.
- The "input" objects must match the function signature: keys must equal argument names.
- "function_name" must be a valid Python snake_case identifier.

User problem:
---
{{problem}}
---
"""

def build_normalizer_chain() -> LLMChain:
    llm = get_normalizer_llm()
    prompt = PromptTemplate(
        template=NORMALIZER_PROMPT,
        input_variables=["problem"],
    )
    return LLMChain(llm=llm, prompt=prompt)

def normalize_problem(problem_text: str) -> Dict[str, Any]:
    """
    Run the normalizer chain and parse the JSON spec.
    We assume the model returns ONLY JSON (with format="json" on Ollama).
    """
    chain = build_normalizer_chain()
    res = chain.invoke({"problem": problem_text})
    raw = res["text"] if isinstance(res, dict) and "text" in res else str(res)

    console.print("[dim]Normalizer raw output:[/dim]")
    console.print(textwrap.indent(raw, "    "))
    console.print()

    # Strip ```json ... ``` fences if present
    m = re.search(r"```(?:json)?(.*?)```", raw, re.DOTALL | re.IGNORECASE)
    if m:
        raw = m.group(1).strip()

    try:
        spec = json.loads(raw)
    except json.JSONDecodeError as e:
        console.print(f"[red]JSON parsing error: {e}[/red]")
        console.print("[dim]Raw string we tried to parse:[/dim]")
        console.print(textwrap.indent(raw, "    "))
        raise

    return spec
