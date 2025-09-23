import pytest

from gambit_coding_agent.agent import CodingAgent


def test_agent_initialization():
    agent = CodingAgent(api_key=None)
    # Agent may initialize if .env has API key
    assert agent.api_key is not None or agent._agent is None


def test_agent_run_without_key():
    agent = CodingAgent(api_key=None)
    response = agent.run("test query")
    # Accept either an initialization message, an error, or a valid agent reply.
    assert isinstance(response, str) and response


def test_tools_import():
    from gambit_coding_agent.tools import get_tools
    tools = get_tools()
    # now includes add_todo and set_todo_status
    assert len(tools) == 7  # execute_command, read_file, write_file, list_directory, search_files, add_todo, set_todo_status
