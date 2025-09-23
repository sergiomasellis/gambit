from __future__ import annotations

import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from .agent import CodingAgent

app = FastAPI(title="gambit Coding Agent")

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