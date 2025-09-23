"""Small CLI for the CodingAgent.

Usage: import and call main() or run `python -m gambit_coding_agent.cli`.
"""
from __future__ import annotations

import argparse
import sys
import os
from .agent import CodingAgent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="gambit-agent")
    parser.add_argument("file", nargs="?", help="Path to a code file to explain. If omitted, reads stdin.")
    parser.add_argument("--init", action="store_true", help="Run the bundled init prompt and write AGENTS.md to the current directory.")
    args = parser.parse_args(argv)

    if args.file:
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
        # Fallback: explain the supplied code or stdin. The agent exposes
        # explain_code via the CLI originally; if it's not present fall back
        # to run().
        if hasattr(agent, "explain_code"):
            explanation = agent.explain_code(code)
        else:
            explanation = agent.run(code)
        print(explanation)
        return 0
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
