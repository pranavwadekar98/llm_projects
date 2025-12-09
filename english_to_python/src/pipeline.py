import json
import textwrap
from typing import Dict, Any

from .normalizer import normalize_problem
from .codegen import generate_solution_code
from .runner import (
    ensure_solutions_dir,
    make_solution_filename,
    save_code_to_file,
    run_python_file,
)
from .ui import console

def solve_problem(problem_text: str) -> Dict[str, Any]:
    """
    Full pipeline:
      English -> spec -> code -> file -> run -> results.
    """
    # 1) normalize
    spec = normalize_problem(problem_text)

    console.print("[bold]Normalized spec:[/bold]")
    console.print(textwrap.indent(json.dumps(spec, indent=2), "    "))
    console.print()

    # 2) generate code
    console.print("[cyan]Generating Python solution with Qwen...[/cyan]\n")
    code = generate_solution_code(spec)

    console.print("[bold]Generated code (first 40 lines):[/bold]")
    preview = "\n".join(code.splitlines()[:40])
    console.print(textwrap.indent(preview, "    "))
    console.print()

    # 3) ask to save & run
    confirm = input("Save this code to a file and run it? (y/n): ").strip().lower()
    if confirm not in {"y", "yes"}:
        console.print("[yellow]Skipping execution.[/yellow]\n")
        return {"spec": spec, "code": code, "skipped": True}

    ensure_solutions_dir()
    title = spec.get("title") or problem_text.splitlines()[0]
    path = make_solution_filename(title)
    save_code_to_file(code, path)
    console.print(f"[green]Saved solution to:[/green] {path}")

    # 4) run
    console.print("[cyan]Running the solution script...[/cyan]\n")
    rc, out, err = run_python_file(path)

    console.print(f"[bold]Return code:[/bold] {rc}\n")

    console.print("[bold]STDOUT:[/bold]")
    if out.strip():
        console.print(textwrap.indent(out, "    "))
    else:
        console.print("    [dim]<no stdout>[/dim]")

    console.print("\n[bold]STDERR:[/bold]")
    if err.strip():
        console.print(textwrap.indent(err, "    "))
    else:
        console.print("    [dim]<no stderr>[/dim]")

    console.print("\n" + "-" * 60 + "\n")

    return {
        "spec": spec,
        "code": code,
        "file": path,
        "return_code": rc,
        "stdout": out,
        "stderr": err,
        "skipped": False,
    }
