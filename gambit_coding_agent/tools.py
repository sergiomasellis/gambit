"""Tools for the coding agent."""

import os
import subprocess
from typing import List, Optional


def execute_command(command: str, logger: Optional[callable] = None) -> str:
    """Execute a bash command and return the output."""
    if logger:
        logger(f"Executing command: {command}")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        return result.stdout + result.stderr
    except Exception as e:
        return str(e)


def read_file(file_path: str, logger: Optional[callable] = None) -> str:
    """Read the contents of a file."""
    if logger:
        logger(f"Reading file: {file_path}")
    try:
        with open(file_path, 'r') as f:
            return f.read()
    except Exception as e:
        return str(e)


def write_file(file_path: str, content: str, logger: Optional[callable] = None) -> str:
    """Write content to a file."""
    if logger:
        logger(f"Writing file: {file_path}")
    try:
        with open(file_path, 'w') as f:
            f.write(content)
        return f"File {file_path} written successfully."
    except Exception as e:
        return str(e)


def list_directory(path: str, logger: Optional[callable] = None) -> str:
    """List files and directories in a path."""
    if logger:
        logger(f"Listing directory: {path}")
    try:
        return '\n'.join(os.listdir(path))
    except Exception as e:
        return str(e)


def search_files(pattern: str, path: str = ".", logger: Optional[callable] = None) -> str:
    """Search for a pattern in files using ripgrep (rg).

    This tries to call the `rg` binary (ripgrep) for fast searching. If `rg`
    isn't available on the system a pure-Python fallback will recursively
    scan files under `path` and return matching lines in the format
    'filepath:line:match'.
    """
    if logger:
        logger(f"Searching for pattern '{pattern}' in {path}")
    # Prefer calling the ripgrep binary directly (avoids shell quoting issues).
    try:
        cmd = ["rg", "--line-number", "--hidden", "--no-ignore-vcs", pattern, path]
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.stdout + result.stderr
    except FileNotFoundError:
        # ripgrep not installed; fall back to a simple Python-based search.
        try:
            import re

            regex = re.compile(pattern)
            matches = []
            for root, dirs, files in os.walk(path):
                for fname in files:
                    fpath = os.path.join(root, fname)
                    try:
                        with open(fpath, "r", errors="replace") as f:
                            for i, line in enumerate(f, start=1):
                                if regex.search(line):
                                    matches.append(f"{fpath}:{i}:{line.rstrip()}")
                    except Exception:
                        # ignore files we can't read (binary, permission, etc.)
                        continue
            return "\n".join(matches)
        except Exception as e:
            return str(e)
    except Exception as e:
        return str(e)


def get_tools(logger: Optional[callable] = None) -> List:
    """Return the list of tools for the agent.

    Each tool is a named function with a docstring so that code which
    validates tool metadata (for example create_react_agent) can read a
    description for the tool. The functions are thin wrappers around the
    underlying helper implementations above and capture the optional
    logger.
    """

    def execute_command_tool(command: str) -> str:
        """Execute a shell command and return its output."""
        return execute_command(command, logger)

    def read_file_tool(file_path: str) -> str:
        """Read the contents of a file and return them as a string."""
        return read_file(file_path, logger)

    def write_file_tool(file_path: str, content: str) -> str:
        """Write content to a file and return a success message or error."""
        return write_file(file_path, content, logger)

    def list_directory_tool(path: str) -> str:
        """List the files and directories at the given path."""
        return list_directory(path, logger)

    def search_files_tool(pattern: str, path: str = ".") -> str:
        """Search for a pattern in files under path and return matching lines."""
        return search_files(pattern, path, logger)

    return [
        execute_command_tool,
        read_file_tool,
        write_file_tool,
        list_directory_tool,
        search_files_tool,
    ]