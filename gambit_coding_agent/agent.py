"""Coding agent using LangGraph and OpenRouter for free models.

The CodingAgent uses create_react_agent to handle coding tasks with tools for
file operations and command execution.
"""
from __future__ import annotations

import os
from typing import Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass  # Optional dependency

try:
    from langgraph.prebuilt import create_react_agent
    from langchain_openai import ChatOpenAI
    from langchain_core.utils import convert_to_secret_str
except Exception:  # pragma: no cover - optional dependency
    create_react_agent = None  # type: ignore
    ChatOpenAI = None  # type: ignore
    convert_to_secret_str = None  # type: ignore

from .tools import get_tools


class CodingAgent:
    """A coding agent using LangGraph's create_react_agent.

    Supports tools for file operations and command execution.
    """

    def __init__(self, api_key: Optional[str] = None, model: str = "x-ai/grok-4-fast:free", logger: Optional[callable] = None):
        # If caller explicitly provided an api_key (not None) we'll attempt
        # to initialize. If api_key is None but an env var exists we will
        # still record it on the instance. We will attempt initialization
        # whenever an API key is available (explicit or from env).
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY")
        self._api_key_provided = api_key is not None
        self.model = model
        self.logger = logger
        self._agent = None
        # If initialization fails, store the exception string here for diagnostics
        self.last_init_error: Optional[str] = None

        # Attempt to initialize whenever we have a key (explicit or env).
        if self.api_key:
            # Check that optional dependencies are available first
            if create_react_agent is None or ChatOpenAI is None:
                missing = []
                if create_react_agent is None:
                    missing.append("create_react_agent")
                if ChatOpenAI is None:
                    missing.append("ChatOpenAI")
                self.last_init_error = f"missing optional dependencies: {', '.join(missing)}"
                self._agent = None
            else:
                try:
                    api_key_secret = convert_to_secret_str(self.api_key) if convert_to_secret_str else self.api_key
                    llm = ChatOpenAI(
                        api_key=api_key_secret,
                        base_url="https://openrouter.ai/api/v1",
                        model=self.model,
                    )
                    tools = get_tools(logger=self.logger)

                    # Load an optional system prompt from the prompts directory
                    system_prompt = None
                    try:
                        prompts_dir = os.path.join(os.path.dirname(__file__), "prompts")
                        prompt_path = os.path.join(prompts_dir, "system.prompt.md")
                        if os.path.exists(prompt_path):
                            with open(prompt_path, "r", encoding="utf-8") as _f:
                                system_prompt = _f.read()
                    except Exception:
                        # Don't fail initialization for prompt read errors; record via logger if present
                        try:
                            if self.logger:
                                self.logger("Warning: failed to read system prompt; continuing without it.")
                        except Exception:
                            pass

                    # Pass the system prompt (or None) to create_react_agent. The prebuilt function
                    # accepts `prompt` and will handle None gracefully.
                    self._agent = create_react_agent(llm, tools, prompt=system_prompt)
                except Exception:
                    # Keep the exception text for diagnostics but don't expose secrets
                    try:
                        import traceback

                        self.last_init_error = traceback.format_exc().splitlines()[-1]
                    except Exception:
                        self.last_init_error = "initialization failed"
                    self._agent = None

    def diagnose(self) -> dict:
        """Return non-sensitive diagnostics about initialization.

        Does not include the API key itself.
        """
        return {
            "api_key_set": bool(self.api_key),
            "api_key_provided_explicitly": self._api_key_provided,
            "has_create_react_agent": create_react_agent is not None,
            "has_chat_openai": ChatOpenAI is not None,
            "has_convert_to_secret_str": convert_to_secret_str is not None,
            "agent_initialized": bool(self._agent),
            "model": self.model,
            "last_init_error": self.last_init_error,
        }

    def run(self, query: str) -> str:
        """Run the agent with a query and return the response."""
        if not self._agent:
            return "Agent not initialized. Check API key and dependencies."

        try:
            response = self._agent.invoke({"messages": [("human", query)]})
            return response["messages"][-1].content
        except Exception as e:
            return f"Error running agent: {e}"