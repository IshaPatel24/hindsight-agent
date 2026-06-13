"""
memory.py — Hindsight retain/recall wrappers.

This is the core of what makes this agent different from a stateless chatbot.
Every support interaction is stored. Every new conversation recalls relevant history.
The agent never forgets a customer.
"""

import os
import json
import httpx
from datetime import datetime, timezone
from typing import List, Optional
from backend.models import TicketMemory, SentimentLevel


HINDSIGHT_API_KEY = os.getenv("HINDSIGHT_API_KEY", "")
HINDSIGHT_ORG_ID = os.getenv("HINDSIGHT_ORG_ID", "")
HINDSIGHT_BASE_URL = "https://api.hindsight.vectorize.io/v1"
AGENT_ID = "hindsight-support-agent"


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {HINDSIGHT_API_KEY}",
        "X-Org-ID": HINDSIGHT_ORG_ID,
        "Content-Type": "application/json",
    }


async def retain_interaction(
    customer_id: str,
    customer_name: str,
    issue: str,
    resolution: str,
    worked: bool,
    sentiment: SentimentLevel,
    tags: List[str] = [],
) -> bool:
    """
    Store a support interaction in Hindsight memory.
    Called at the end of every resolved ticket.

    The agent builds a memory bank per customer — each retain adds
    one more data point it can use to serve that customer better next time.
    """
    memory_content = {
        "customer_id": customer_id,
        "customer_name": customer_name,
        "issue": issue,
        "resolution": resolution,
        "resolution_worked": worked,
        "sentiment_at_resolution": sentiment.value,
        "tags": tags,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    payload = {
        "agent_id": AGENT_ID,
        "user_id": customer_id,
        "content": json.dumps(memory_content),
        "metadata": {
            "type": "support_ticket",
            "sentiment": sentiment.value,
            "worked": str(worked),
        },
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"{HINDSIGHT_BASE_URL}/retain",
                headers=_headers(),
                json=payload,
            )
            resp.raise_for_status()
            return True
    except Exception as e:
        print(f"[Hindsight] retain failed: {e}")
        # Graceful degradation — agent still works, just without memory persistence
        return False


async def recall_customer_history(
    customer_id: str,
    current_issue: str,
    top_k: int = 5,
) -> List[dict]:
    """
    Recall the most relevant past interactions for this customer.

    This is what makes the agent feel like it actually knows the customer.
    Instead of starting every conversation cold, we inject their history
    into the LLM prompt so it can reference past issues, known fixes,
    and the customer's frustration level.
    """
    payload = {
        "agent_id": AGENT_ID,
        "user_id": customer_id,
        "query": current_issue,
        "top_k": top_k,
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"{HINDSIGHT_BASE_URL}/recall",
                headers=_headers(),
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()
            memories = data.get("memories", [])
            # Parse each memory's content back from JSON string
            parsed = []
            for m in memories:
                try:
                    content = json.loads(m.get("content", "{}"))
                    parsed.append({
                        "content": content,
                        "score": m.get("score", 0),
                        "id": m.get("id", ""),
                    })
                except Exception:
                    parsed.append({"content": m, "score": 0, "id": ""})
            return parsed
    except Exception as e:
        print(f"[Hindsight] recall failed: {e}")
        return []


def format_memories_for_prompt(memories: List[dict]) -> str:
    """
    Convert recalled memories into a clean text block for the LLM system prompt.
    This is injected before every agent response so the LLM has full context.
    """
    if not memories:
        return "No previous interactions found for this customer."

    lines = ["CUSTOMER HISTORY (from Hindsight memory):"]
    for i, m in enumerate(memories, 1):
        c = m.get("content", {})
        if isinstance(c, dict):
            lines.append(
                f"\n[Interaction {i}]"
                f"\n  Issue: {c.get('issue', 'N/A')}"
                f"\n  Resolution: {c.get('resolution', 'N/A')}"
                f"\n  Worked: {c.get('resolution_worked', 'unknown')}"
                f"\n  Customer mood: {c.get('sentiment_at_resolution', 'unknown')}"
                f"\n  Date: {c.get('timestamp', 'unknown')[:10]}"
            )
        else:
            lines.append(f"\n[Interaction {i}]: {str(c)[:200]}")

    return "\n".join(lines)


def extract_memory_highlights(memories: List[dict]) -> List[str]:
    """Return short human-readable highlights shown in the UI."""
    highlights = []
    for m in memories[:3]:
        c = m.get("content", {})
        if isinstance(c, dict):
            issue = c.get("issue", "")[:60]
            worked = "✅" if c.get("resolution_worked") else "❌"
            highlights.append(f"{worked} {issue}")
    return highlights
