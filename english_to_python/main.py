from src.pipeline import solve_problem
from src.ui import console

def repl():
    console.print("[bold green]2-Stage Code Solver (Normalizer + Qwen)[/bold green]")
    console.print("Paste a problem statement (English / LeetCode-style).")
    console.print("End input with an empty line. Type 'exit' on a blank line to quit.\n")

    while True:
        console.print("[bold]Enter problem statement:[/bold]")
        lines = []
        while True:
            line = input()
            if not line.strip() and not lines:
                # empty line with nothing entered => maybe exit
                confirm_exit = input("Exit? (y/n): ").strip().lower()
                if confirm_exit in {"y", "yes"}:
                    return
                else:
                    console.print("Okay, continue.\n")
                    break
            if not line.strip() and lines:
                break
            lines.append(line)

        if not lines:
            continue

        problem = "\n".join(lines).strip()
        try:
            solve_problem(problem)
        except Exception as e:
            console.print(f"[red]Pipeline error: {e}[/red]\n")

if __name__ == "__main__":
    repl()
