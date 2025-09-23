import pytest

from gambit_coding_agent.tools import get_tools


def _find_tool_by_name(tools, name: str):
    for t in tools:
        if getattr(t, "__name__", "") == name:
            return t
    return None


def test_add_and_set_todo_cycle():
    tools = get_tools()
    add_todo = _find_tool_by_name(tools, "add_todo_tool")
    set_status = _find_tool_by_name(tools, "set_todo_status_tool")

    assert add_todo is not None
    assert set_status is not None

    res = add_todo("task-xyz", ["write tests", "update docs"])
    assert res.get("task_id") == "task-xyz"
    todos = res.get("todos")
    assert isinstance(todos, list) and len(todos) == 2

    first = todos[0]
    todo_id = first.get("id")
    assert todo_id

    upd = set_status("task-xyz", todo_id, "done")
    assert upd.get("status") == "success"
    assert upd.get("todo", {}).get("status") == "done"
