"""
Minimal FastAPI server exposing the work agent over HTTP so a web (or Slack)
frontend can chat with it.

Run with:
    export GEMINI_API_KEY="your_api_key_here"
    uvicorn server:app --reload
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import agent as agent_module

_agent_cm = None
_agent = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _agent_cm, _agent
    _agent_cm = agent_module.get_agent()
    _agent = await _agent_cm.__aenter__()
    yield
    await _agent_cm.__aexit__(None, None, None)


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this before deploying beyond localhost
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    response = await _agent.chat(req.message)
    return ChatResponse(reply=await response.text())


# Serve the simple chat frontend at /
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")