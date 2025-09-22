"""Small CLI for the CodingAgent.

Usage: import and call main() or run `python -m gambit_coding_agent.cli`.
"""
from __future__ import annotations

import argparse
import sys
from .agent import CodingAgent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="gambit-agent")
    parser.add_argument("file", nargs="?", help="Path to a code file to explain. If omitted, reads stdin.")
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
    try:
        explanation = agent.explain_code(code)
        print(explanation)
        return 0
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
