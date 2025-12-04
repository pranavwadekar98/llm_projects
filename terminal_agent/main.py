from rich.console import Console

from .src.planner import plan_command
from .src.executor import execute_command

console = Console()

def repl():
    """Main read-evaluate-print loop for the AI Terminal Agent."""
    console.print("[bold green]AI Terminal Agent[/bold green]")
    console.print("Type a request (or 'exit' or 'quit'):")

    while True:
        try:
            user_request = input("\n> ").strip()
            if user_request.lower() in {"exit", "quit"}:
                break
            if not user_request:
                continue

            plan = plan_command(user_request)

            if plan.get("action") == "error":
                console.print(f"\n[red]Error:[/red] {plan.get('explanation', 'Could not create a valid plan.')}")
                continue

            console.print("\n[bold]Proposed action:[/bold]")
            console.print(f"  - [cyan]Command:[/cyan] [bright_magenta]{plan.get('command')}[/bright_magenta]")
            console.print(f"  - [cyan]Explanation:[/cyan] {plan.get('explanation')}")

            safety_ok = plan.get("_safety_ok", False)
            safety_color = "green" if safety_ok else "red"
            console.print(f"  - [cyan]Safety Check:[/cyan] [{safety_color}]{plan.get('_safety_reason', 'N/A')}[/{safety_color}]")

            if safety_ok:
                try:
                    confirm = input("Execute this command? [y/N] ").lower().strip()
                    if confirm == 'y':
                        console.print("\n[bold]Executing command...[/bold]\n")
                        return_code, stdout, stderr = execute_command(plan["command"])
                        if stdout:
                            console.print("[bold green]Output:[/bold green]")
                            console.print(stdout)
                        if stderr:
                            console.print("[bold red]Errors:[/bold red]")
                            console.print(stderr)
                    else:
                        console.print("[yellow]Execution cancelled.[/yellow]")
                except KeyboardInterrupt:
                    console.print("\n[yellow]Execution cancelled by user.[/yellow]")
            else:
                console.print("\n[yellow]Command is considered unsafe. Execution aborted.[/yellow]")

        except KeyboardInterrupt:
            console.print("\n\n[bold red]Exiting agent.[/bold red]")
            break
        except Exception as e:
            console.print(f"\n[bold red]An unexpected error occurred in the REPL: {e}[/bold red]")

if __name__ == "__main__":
    repl()
