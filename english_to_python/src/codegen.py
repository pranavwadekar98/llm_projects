import json
import re
from typing import Dict, Any

from langchain import LLMChain, PromptTemplate

from .llm_models import get_code_llm

CODE_PROMPT = """
You are an expert competitive programmer and senior software engineer.

You are given a coding problem specification as JSON:

{spec_json}

Write a complete Python 3 program in a SINGLE file that solves this problem.

Requirements:
- Implement a function with this exact signature:

    def {function_name}({arg_list}) -> {return_type}:

- Use Python type hints.
- Use an efficient algorithm that satisfies the constraints.
- After the function, write:

    if __name__ == "__main__":
        # write tests using the 'examples' and 'hidden_tests' from the spec
        # call the function multiple times and print the results
        # prints should clearly show inputs and outputs

- Do NOT read from stdin.
- Do NOT use input() or argparse.
- Do NOT rely on command-line arguments.
- When run with `python file.py`, the script should execute the tests and print results.

Output format:
- Return ONLY valid Python code.
- NO markdown, NO ``` fences, NO explanations.
"""

def build_code_chain() -> LLMChain:
    llm = get_code_llm()
    prompt = PromptTemplate(
        template=CODE_PROMPT,
        input_variables=["spec_json", "function_name", "arg_list", "return_type"],
    )
    return LLMChain(llm=llm, prompt=prompt)

def generate_solution_code(spec: Dict[str, Any]) -> str:
    """
    Call Model B (Qwen) to generate Python code from spec.
    """
    chain = build_code_chain()

    spec_json = json.dumps(spec, ensure_ascii=False, indent=2)
    fn_name = spec.get("function_name", "solve")
    args = spec.get("arguments", [])
    arg_list = ", ".join(f"{a['name']}: {a['type']}" for a in args) if args else ""
    return_type = spec.get("return_type", "Any")

    res = chain.invoke({
        "spec_json": spec_json,
        "function_name": fn_name,
        "arg_list": arg_list,
        "return_type": return_type,
    })
    raw = res["text"].strip() if isinstance(res, dict) else str(res).strip()

    # Strip code fences if model ignored instructions
    fence_pattern = re.compile(r"```(?:python)?(.*?)```", re.DOTALL | re.IGNORECASE)
    m = fence_pattern.search(raw)
    if m:
        raw = m.group(1).strip()

    return raw
