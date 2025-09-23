"""Tools for the coding agent."""

import os
import subprocess
import uuid
from typing import List, Optional, Dict, Any


def execute_command(command: str, logger: Optional[callable] = None) -> str:
    """Execute a bash command and return the output."""
    if logger:
        logger(f"Executing command: {command}")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if logger:
            logger(f"{result.stdout + result.stderr}")
        return result.stdout + result.stderr
    except Exception as e:
        return str(e)


def read_file(file_path: str, logger: Optional[callable] = None) -> str:
    """Read the contents of a file."""
    if logger:
        logger(f"Reading file: {file_path}")
    try:
        with open(file_path, 'r') as f:
            file_content = f.read()
            if logger:
                logger(f"{file_content[:200]}")
            return file_content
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
        result = '\n'.join(os.listdir(path))
        if logger:
            logger(f"{result}")
        return result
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


def add_todo(task_id: str, texts: List[str], store: Dict[str, List[Dict[str, Any]]], logger: Optional[callable] = None) -> dict:
    """Add multiple todo items to the provided in-memory task store.

    This is a module-level helper so callers (and tests) can reuse the
    implementation independently of the agent tool wrapper. Each todo will be
    assigned a UUID hex id and default status 'idle'.
    """
    if logger:
        logger(f"Adding {len(texts)} todos to task {task_id}")
    todos: List[Dict[str, Any]] = []
    bucket = store.setdefault(task_id, [])
    for t in texts:
        todo = {
            "id": uuid.uuid4().hex,
            "status": "idle",
            "text": t,
        }
        bucket.append(todo)
        if logger:
            logger(f"Added todo: {todo} to task: {task_id}")
        todos.append(todo)
    return {"task_id": task_id, "todos": todos}


def set_todo_status(task_id: str, todo_id: str, status: str, store: Dict[str, List[Dict[str, Any]]], logger: Optional[callable] = None) -> dict:
    """Set the status of a todo item for the given task in the provided store.

    Returns a simple status object indicating success or failure.
    """
    if logger:
        logger(f"Setting status for todo {todo_id} on task {task_id} -> {status}")
    for todo in store.get(task_id, []):
        if todo.get("id") == todo_id:
            todo["status"] = status
            if logger:
                logger(f"Todo {todo_id} updated: {todo}")
            return {"status": "success", "task_id": task_id, "todo": todo}
    return {"status": "not_found", "task_id": task_id, "todo_id": todo_id}


def get_tools(logger: Optional[callable] = None) -> List:
    """Return the list of tools for the agent.

    Each tool is a named function with a docstring so that code which
    validates tool metadata (for example create_react_agent) can read a
    description for the tool. The functions are thin wrappers around the
    underlying helper implementations above and capture the optional
    logger.
    """

    # Per-agent in-memory storage for todos grouped by a task id. This keeps the
    # implementation simple and side-effect free on disk while remaining useful
    # for agents that call these tools during a single run.
    todos_by_task: Dict[str, List[Dict[str, Any]]] = {}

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
    
    def add_todo_tool(task_id: str, texts: List[str]) -> dict:
        """Tool wrapper for add_todo; uses the per-agent in-memory store."""
        return add_todo(task_id, texts, todos_by_task, logger)

    def set_todo_status_tool(task_id: str, todo_id: str, status: str) -> dict:
        """Tool wrapper for set_todo_status; uses the per-agent in-memory store."""
        return set_todo_status(task_id, todo_id, status, todos_by_task, logger)

    return [
        execute_command_tool,
        read_file_tool,
        write_file_tool,
        list_directory_tool,
        search_files_tool,
        add_todo_tool,
        set_todo_status_tool,
    ]