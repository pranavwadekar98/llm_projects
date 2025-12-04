import json
import regex as re
from typing import Dict, Any

from langchain_community.llms import Ollama
from langchain import LLMChain, PromptTemplate
from langchain.output_parsers import PydanticOutputParser
from rich.console import Console

from .models import PlanModel
from .safety import is_command_safe

console = Console()

JSON_BRACE_RE = re.compile(r"(\{(?:[^{}]|(?R))*\})", re.DOTALL)

def extract_json_candidate(text: str) -> str:
    if "{" in text and "}" in text:
        start = text.find("{")
        end = text.rfind("}")
        candidate = text[start:end+1].strip()
        if '"' in candidate and ':' in candidate:
            return candidate
    m = JSON_BRACE_RE.search(text)
    if m:
        return m.group(1)
    return text

def get_llm():
    return Ollama(model="llama2")

def build_command_planner_chain(llm):
    parser = PydanticOutputParser(pydantic_object=PlanModel)
    format_instructions = parser.get_format_instructions()

    prompt_text = (
        "You are a command-line assistant for macOS.\n\n"
        "Your job is to convert the user's natural language request into ONE safe shell command for MACOS.\n\n"
        "IMPORTANT: Follow the format instructions exactly. Return *ONLY* valid JSON and nothing else.\n\n"
        "FORMAT INSTRUCTIONS:\n"
        "{format_instructions}\n\n"
        "Rules:\n"
        "- The command must be a single shell command string, POSIX compatible and MACOS compatible.\n"
        "- Use safe read-only commands when possible (ls, find, grep, cat, du, wc, head, tail).\n"
        "- NEVER return destructive commands (rm, sudo, mv, dd, mkfs, chmod 777, curl | sh).\n"
        "- If the request is unsafe, return a safe read-only alternative and explain why.\n\n"
        "User request: {user_request}\n\n"
        "Remember: return valid JSON only and NOTHING ELSE."
    )

    prompt = PromptTemplate(
        template=prompt_text,
        input_variables=["user_request"],
        partial_variables={"format_instructions": format_instructions}
    )

    return LLMChain(llm=llm, prompt=prompt), parser

def plan_command(user_request: str, max_retries: int = 2) -> Dict[str, Any]:
    llm = get_llm()
    chain, parser = build_command_planner_chain(llm)
    
    response = chain.invoke({"user_request": user_request})
    llm_output = response.get("text", "") if isinstance(response, dict) else response

    for attempt in range(max_retries + 1):
        console.print(f"[dim]Parse attempt {attempt + 1}... LLM Output:[/dim]\n{llm_output}\n")
        try:
            candidate = extract_json_candidate(llm_output)
            
            parsed_json = json.loads(candidate)
            if "action" not in parsed_json:
                parsed_json["action"] = "run_command"

            plan_obj = parser.pydantic_object.parse_obj(parsed_json)
            plan = plan_obj.dict()

            command_to_check = plan.get("command", "")
            ok, reason = is_command_safe(command_to_check)
            plan["_safety_ok"] = ok
            plan["_safety_reason"] = reason

            return plan

        except Exception as e:
            console.print(f"[red]Parse attempt {attempt + 1} failed: {e}[/red]")
            if attempt >= max_retries:
                break

            retry_message = (
                "Your previous response could not be parsed. "
                "Please return EXACTLY the JSON object that matches the schema (no surrounding text). "
                "Use double quotes and valid JSON only.\n\nPrevious output:\n" + (llm_output or "")
            )
            try:
                llm_output = llm.invoke(retry_message)
            except Exception as ie:
                console.print(f"[red]LLM retry invocation failed: {ie}[/red]")
                break

    return {
        "action": "error",
        "command": "",
        "explanation": f"Failed to parse a valid plan after {max_retries + 1} attempts. Last raw output:\n{llm_output}"
    }