# AGENTS.md

## Build/Lint/Test Commands

- Run the Textual TUI: `python main.py tui`
- Run the FastAPI server: `python main.py uv`
- Run all tests: `pytest`
- Run a single test: `pytest tests/test_agent.py::test_function_name`
- Install dependencies: `uv sync` (using uv package manager)
- No specific lint commands defined; use `ruff` or `black` if available for formatting.

## Code Style Guidelines

- **Imports**: Standard library first, then third-party, then local. Use `from __future__ import annotations`.
- **Formatting**: Follow PEP 8; use 4 spaces for indentation, max line length 88.
- **Types**: Use type hints extensively for functions, variables, and class attributes.
- **Naming**: snake_case for functions and variables; PascalCase for classes.
- **Error Handling**: Raise specific exceptions like ValueError; use try-except for optional dependencies.
- **Comments**: Include docstrings for modules, classes, and functions.
- **Other**: Use relative imports within packages; handle optional dependencies gracefully. API keys are loaded from .env file using python-dotenv.

No Cursor rules (.cursor/rules/ or .cursorrules) or Copilot rules (.github/copilot-instructions.md) found.