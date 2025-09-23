"""Small CLI for the CodingAgent.

Usage: import and call main() or run `python -m gambit_coding_agent.cli`.

This CLI supports a headless mode via `--message` / `-m` which will send
the provided message directly to the agent (bypassing file/stdin processing).
"""
from __future__ import annotations

import argparse
import sys
import os
from .agent import CodingAgent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="gambit-agent")
    parser.add_argument("file", nargs="?", help="Path to a code file to explain. If omitted, reads stdin.")
    # Headless mode: provide a message directly on the command line
    parser.add_argument("--message", "-m", help="Run the agent headless with this message (bypasses file/stdin).")
    parser.add_argument("--init", action="store_true", help="Run the bundled init prompt and write AGENTS.md to the current directory.")
    args = parser.parse_args(argv)

    # If a message is provided, treat this as headless mode and bypass
    # the usual file/stdin explanation flow.
    code = None
    if args.message is not None:
        code = args.message
    elif args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as f:
                code = f.read()
        except Exception as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            return 2
    else:
        code = sys.stdin.read()

    agent = CodingAgent()

    if args.init:
        # Use the slash command registry so new commands can be added easily.
        try:
            from .slash_commands import get as _get_slash_command

            handler = _get_slash_command("init")
            if handler is None:
                print("Init handler not available", file=sys.stderr)
                return 2

            result = handler(agent, os.getcwd(), "", lambda m: print(f"[tool] {m}"))
            print(result)
            return 0
        except Exception as e:
            print(f"Error running init handler: {e}", file=sys.stderr)
            return 1

    try:
        # If the agent provides an explain_code helper use it for code
        # explanation tasks; otherwise call run(). If headless message was
        # provided, we always call run() with that message.
        if args.message is not None:
            result = agent.run(code)
        else:
            if hasattr(agent, "explain_code"):
                result = agent.explain_code(code)
            else:
                result = agent.run(code)
        print(result)
        return 0
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
