"""
main.py — FastAPI app for Hindsight Support Agent.

Routes:
  POST /chat        — main chat endpoint
  POST /resolve     — mark ticket resolved + store memory
  GET  /history     — get customer memory summary
  GET  /            — serve frontend
"""

import os
import uuid
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional

from backend.agent import handle_message
from backend.memory import recall_customer_history, retain_interaction, format_memories_for_prompt
from backend.models import ChatMessage, SentimentLevel

app = FastAPI(
    title="Hindsight Support Agent",
    description="AI support agent with persistent memory via Hindsight",
    version="1.0.0",
)


# ── Request/Response Models ────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    customer_id: str
    customer_name: str
    message: str
    session_id: Optional[str] = None


class ResolveRequest(BaseModel):
    customer_id: str
    customer_name: str
    issue: str
    resolution: str
    worked: bool
    sentiment: str = "neutral"
    tags: list = []


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.post("/chat")
async def chat(req: ChatRequest):
    """
    Main chat endpoint. Every message triggers:
      1. Hindsight recall (customer history)
      2. LLM response with memory context
      3. Optional Hindsight retain (if resolution detected)
    """
    session_id = req.session_id or str(uuid.uuid4())

    response = await handle_message(
        customer_id=req.customer_id,
        customer_name=req.customer_name,
        message=req.message,
        session_id=session_id,
    )

    return {
        "reply": response.reply,
        "session_id": response.session_id,
        "memories_used": response.memories_used,
        "memory_highlights": response.memory_highlights,
        "sentiment": response.sentiment_detected.value,
        "escalate": response.escalate,
    }


@app.post("/resolve")
async def resolve_ticket(req: ResolveRequest):
    """
    Explicitly store a resolved interaction in Hindsight.
    Call this when an agent manually marks a ticket as resolved.
    """
    try:
        sentiment = SentimentLevel(req.sentiment)
    except ValueError:
        sentiment = SentimentLevel.neutral

    success = await retain_interaction(
        customer_id=req.customer_id,
        customer_name=req.customer_name,
        issue=req.issue,
        resolution=req.resolution,
        worked=req.worked,
        sentiment=sentiment,
        tags=req.tags,
    )

    if not success:
        raise HTTPException(status_code=500, detail="Failed to store memory in Hindsight")

    return {"status": "stored", "customer_id": req.customer_id}


@app.get("/history/{customer_id}")
async def get_history(customer_id: str, query: str = "support history"):
    """
    Return a customer's full memory summary from Hindsight.
    Useful for the agent dashboard or pre-call briefing.
    """
    memories = await recall_customer_history(
        customer_id=customer_id,
        current_issue=query,
        top_k=10,
    )
    summary = format_memories_for_prompt(memories)
    return {
        "customer_id": customer_id,
        "total_interactions": len(memories),
        "summary": summary,
        "memories": [m.get("content") for m in memories],
    }


@app.get("/health")
async def health():
    return {"status": "ok", "agent": "hindsight-support-agent"}


@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serve the chat UI."""
    frontend_path = Path(__file__).parent.parent / "frontend" / "index.html"
    if frontend_path.exists():
        return HTMLResponse(content=frontend_path.read_text())
    return HTMLResponse(content="<h1>Frontend not found. See /docs</h1>")
