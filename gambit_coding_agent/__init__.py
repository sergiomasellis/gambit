"""gambit Coding Agent package

This package provides a coding agent using LangGraph for coding tasks with tools.
"""

from .agent import CodingAgent
from .cli import main as cli_main
from .tools import get_tools

__all__ = ["CodingAgent", "cli_main", "get_tools"]