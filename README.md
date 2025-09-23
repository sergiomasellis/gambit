# Gambit Coding Agent

A tiny coding agent powered by LangChain and OpenAI-compatible APIs (via OpenRouter) to explain code snippets or respond to general messages about coding. It also supports tool usage for file operations and command execution in a controlled environment.

<img width="1275" height="789" alt="image" src="https://github.com/user-attachments/assets/35643b5c-0b1c-48fd-8b17-f0008617f352" />


## Installation

1. Ensure you have Python >=3.12.

2. Install dependencies using uv (recommended):

   ```bash
   uv sync
   ```

   Or with pip:

   ```bash
   pip install -e .
   ```

3. Set up your API key: Create a `.env` file in the project root with:

   ```
   OPENROUTER_API_KEY=your_api_key_here
   ```

   Get a free API key from [OpenRouter](https://openrouter.ai).

## Usage

### Textual TUI

Launch the interactive Textual-based UI for chatting with the agent:

```bash
python main.py tui
```

### FastAPI Server

Start the API server:

```bash
python main.py uv
```

The server will be available at http://127.0.0.1:8000.

Use tools like curl or Postman to interact with it.

#### API Endpoints

- **POST /explain**

  Get an explanation for a provided code snippet.

  **Request Body:**

  ```json
  {
    "code": "def hello(): print('Hello, World!')",
    "api_key": "optional_override_key"
  }
  ```

  **Response:**

  ```json
  {
    "explanation": "This function defines a simple procedure that prints 'Hello, World!' to the console."
  }
  ```

- **POST /message**

  Send a free-form message to the agent (e.g., coding questions).

  **Request Body:**

  ```json
  {
    "message": "What is a Python decorator?"
  }
  ```

  **Response:**

  ```json
  {
    "response": "A Python decorator is a design pattern..."
  }
  ```

- **GET /status**

  Check server status regarding API key and agent initialization.

  **Response:**

  ```json
  {
    "has_env_api_key": true,
    "agent_initialized": true
  }
  ```

- **GET /diagnose**

  Retrieve diagnostic information for troubleshooting.

## Available Tools

The agent can use the following tools for enhanced functionality:

- **execute_command_tool**: Execute a shell command and return its output.
- **read_file_tool**: Read the contents of a file and return them as a string.
- **write_file_tool**: Write content to a file and return a success message or error.
- **list_directory_tool**: List the files and directories at the given path.
- **search_files_tool**: Search for a pattern in files under path and return matching lines.

These tools allow the agent to interact with the file system and run commands in response to user queries.

## Testing

Run the test suite:

```bash
pytest
```

For a specific test:

```bash
pytest tests/test_agent.py::test_some_function
```

## Development

- For build, lint, and test commands, see [AGENTS.md](AGENTS.md).
- Follow the code style guidelines in AGENTS.md.
- Dependencies are managed via `pyproject.toml`.

## Local development / CLI

You can install the package into a local virtual environment so a `gambit` command
is available while the venv is activated. This is the recommended workflow for
development.

1. Create and activate a virtualenv from the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Bootstrap and upgrade packaging tools (if needed), then install editable:

```powershell
.\.venv\Scripts\python.exe -m ensurepip --upgrade
.\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
.\.venv\Scripts\python.exe -m pip install -e .
```

3. With the venv activated you can run:

```powershell
gambit -m "Explain the Observer pattern in Python."
```

Immediate (no-install) alternative
- If you prefer not to install, the repo includes two lightweight shims in the
  project root:

  - `gambit.ps1` — PowerShell shim: `.\gambit.ps1 -m "message"`
  - `gambit.cmd` — CMD shim: `.\gambit.cmd -m "message"`

  These call `python -m gambit_coding_agent.cli` using the active `python` and
  are useful for quick testing without installing into a venv.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

[Note: Create a LICENSE file with MIT license text if not present.]
