# AI Terminal Agent

The AI Terminal Agent is a command-line assistant that converts natural language requests into safe, executable shell commands for macOS. It uses a large language model (LLM) to understand your intent and provides a layer of safety by validating commands against a whitelist of approved binaries and a blacklist of dangerous patterns.

## Features

-   **Natural Language to Command**: Translates plain English into precise terminal commands.
-   **Safety First**: Includes a safety checker to prevent the execution of potentially harmful commands like `rm`, `sudo`, and `mv`.
-   **Interactive Execution**: Prompts for confirmation before running any command, giving you full control.
-   **Modular Codebase**: The project is structured into clear, maintainable modules for easy extension.

## Prerequisites

-   Python 3.8+
-   [Ollama](https://ollama.ai/) with the `llama2` model pulled.

## Setup

1.  **Clone the Repository**:
    ```bash
    git clone <your-repo-url>
    cd llm_projects
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Pull the LLM Model**:
    Make sure Ollama is running and pull the `llama2` model:
    ```bash
    ollama pull llama2
    ```

## Usage

To start the agent, run the main script from the `llm_projects` directory:

```bash
python -m terminal_agent.main
```

The agent will greet you with a prompt. Type your request in natural language and press Enter.

**Example**:
```
> list all the python files in the current directory
```

The agent will propose a command, explain it, and show a safety check.

```
Proposed action:
  - Command: find . -type f -name "*.py"
  - Explanation: This command finds all files with the .py extension in the current directory.
  - Safety Check: Command appears safe under simple whitelist policy.

Execute this command? [y/N]
```

Type `y` and press Enter to run the command. The output will be displayed in your terminal. To exit, type `exit` or `quit`.

## Project Structure

The codebase is organized into the following modules:

-   `terminal_agent/main.py`: The main entry point containing the REPL loop.
-   `terminal_agent/src/models.py`: Defines the Pydantic data model for the command plan.
-   `terminal_agent/src/safety.py`: Contains the logic for command safety validation.
-   `terminal_agent/src/executor.py`: Handles the execution of shell commands.
-   `terminal_agent/src/planner.py`: Manages all interactions with the language model.

## Safety Features

The agent includes a simple but effective safety layer that:
-   **Whitelists** safe commands (e.g., `ls`, `find`, `grep`).
-   **Blacklists** dangerous patterns (e.g., `rm`, `sudo`, `> /dev/null`).

This reduces the risk of executing destructive commands. Always review the proposed command carefully before confirming execution.
