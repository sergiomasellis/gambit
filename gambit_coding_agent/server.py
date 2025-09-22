"""Simple FastAPI server wrapping the CodingAgent.

Provides a POST /explain endpoint that accepts JSON {"code": "..."}
and returns {"explanation": "..."}.
"""
from __future__ import annotations

import os
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from .agent import CodingAgent

app = FastAPI(title="gambit Coding Agent")


class ExplainRequest(BaseModel):
    code: str
    api_key: Optional[str] = None


class ExplainResponse(BaseModel):
    explanation: str


@app.post("/explain", response_model=ExplainResponse)
def explain(req: ExplainRequest):
    """Return an explanation for the provided code by forwarding a prompt
    to the CodingAgent.run method.
    """
    agent = CodingAgent(api_key=req.api_key or os.environ.get("OPENROUTER_API_KEY"))
    if not req.code or not req.code.strip():
        raise HTTPException(status_code=400, detail="code must not be empty")

    try:
        prompt = f"Please explain the following code:\n\n{req.code}"
        explanation = agent.run(prompt)
        if isinstance(explanation, str) and explanation.startswith("Agent not initialized"):
            # Agent couldn't be initialized due to missing deps or API key
            raise HTTPException(status_code=503, detail=explanation)
        return ExplainResponse(explanation=explanation)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class MessageRequest(BaseModel):
    message: str


class MessageResponse(BaseModel):
    response: str


@app.post("/message", response_model=MessageResponse)
def message(req: MessageRequest):
    """Send a free-form message to the CodingAgent and return its response."""
    agent = CodingAgent()
    if not req.message or not req.message.strip():
        raise HTTPException(status_code=400, detail="message must not be empty")

    try:
        resp = agent.run(req.message)
        if isinstance(resp, str) and resp.startswith("Agent not initialized"):
            raise HTTPException(status_code=503, detail=resp)
        return MessageResponse(response=resp)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/status")
def status():
    """Return non-sensitive status about API key presence and agent initialization.

    This endpoint helps verify that dotenv files or environment variables are
    available to the running process without returning the actual secret.
    """
    env_key = os.environ.get("OPENROUTER_API_KEY")
    agent = CodingAgent(api_key=env_key)
    initialized = bool(getattr(agent, "_agent", None))
    return {
        "has_env_api_key": bool(env_key),
        "agent_initialized": initialized,
    }


@app.get("/diagnose")
def diagnose():
    """Return non-sensitive diagnostics from the CodingAgent.

    This mirrors `CodingAgent.diagnose()` but ensures the API key itself is
    not returned. Useful for debugging why initialization failed.
    """
    env_key = os.environ.get("OPENROUTER_API_KEY")
    agent = CodingAgent(api_key=env_key)
    diag = agent.diagnose()
    # Ensure no secret values are returned; api_key_set is safe but drop the key
    diag.pop("api_key", None)
    return diag
