"""Registry for slash-style commands (e.g. /init).

Handlers are simple callables with the signature:

    handler(agent, cwd, arg_text, logger) -> str

They may perform side-effects (write files) and return a string that will
be displayed to the user. Handlers are executed in a background thread by
the TUI and synchronously by the CLI.
"""
from __future__ import annotations

import os
from typing import Callable, Dict, Optional

from .agent import CodingAgent

SlashHandler = Callable[[CodingAgent, str, str, Optional[Callable[[str], None]]], str]

_registry: Dict[str, SlashHandler] = {}

# Special sentinel value returned by a slash handler to indicate the UI
# should exit. Handlers may return this string (exact match) to request a
# graceful shutdown of the TUI.
EXIT_SENTINEL = "__GAMBIT_EXIT__"


def register(name: str, func: SlashHandler) -> None:
    """Register a slash command handler."""
    _registry[name] = func


def get(name: str) -> Optional[SlashHandler]:
    return _registry.get(name)


def list_commands() -> list[str]:
    """Return the list of registered slash command names (sorted)."""
    return sorted(_registry.keys())


# --- Built-in handlers ---
def _init_handler(agent: CodingAgent, cwd: str, arg_text: str, logger: Optional[Callable[[str], None]] = None) -> str:
    """Run the bundled init.prompt.md against the agent and write AGENTS.md.

    Returns a human-readable status string.
    """
    prompt_path = os.path.join(os.path.dirname(__file__), "prompts", "init.prompt.md")
    try:
        with open(prompt_path, "r", encoding="utf-8") as f:
            prompt = f.read()
    except Exception as e:
        return f"Error reading prompt file: {e}"

    try:
        files = "\n".join(os.listdir(cwd))
    except Exception:
        files = ""

    full_prompt = f"{prompt}\n\nCurrent directory: {cwd}\n\nFiles:\n{files}\n\nArgs:\n{arg_text}"

    # Call the agent synchronously; agent.run is expected to be thread-safe.
    try:
        response = agent.run(full_prompt)
    except Exception as e:
        return f"Error running agent: {e}"

    out_path = os.path.join(cwd, "AGENTS.md")
    try:
        with open(out_path, "w", encoding="utf-8") as out_f:
            out_f.write(response)
    except Exception as e:
        return f"Agent responded but failed to write {out_path}: {e}\n\nResponse:\n{response}"

    return f"Wrote {out_path}\n\n{response}"


# Register the default commands
register("init", _init_handler)


def _quit_handler(agent: CodingAgent, cwd: str, arg_text: str, logger: Optional[Callable[[str], None]] = None) -> str:
    """Request that the TUI exit.

    This handler returns the EXIT_SENTINEL string which the TUI recognizes
    and uses to perform a graceful shutdown. It also logs a short status
    message if a logger was provided.
    """
    if logger is not None:
        try:
            logger("Quitting application...")
        except Exception:
            pass
    return EXIT_SENTINEL


register("quit", _quit_handler)
