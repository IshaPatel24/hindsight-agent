"""
agent.py — The support agent brain.

Two things happen on every message:
  1. recall() — pull relevant history from Hindsight
  2. LLM call — respond with full customer context
  3. retain() — store this interaction for next time (after resolution)
"""

import os
import json
from typing import List, Tuple
from backend.models import AgentResponse, SentimentLevel
from backend.memory import (
    recall_customer_history,
    format_memories_for_prompt,
    extract_memory_highlights,
    retain_interaction,
)

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")
LLM_MODEL = os.getenv("LLM_MODEL", "llama3-70b-8192")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

SYSTEM_PROMPT_TEMPLATE = """You are a knowledgeable, empathetic customer support agent.

{memory_context}

INSTRUCTIONS:
- Use the customer history above to personalize your response
- Reference past issues when relevant ("I see last time you had X issue...")
- If the same resolution failed before, don't suggest it again
- If the customer has been frustrated in past interactions, be extra patient and proactive
- If this is a new customer (no history), greet them warmly
- Keep responses concise but thorough (3-5 sentences max unless complex)
- At the end of your JSON, assess their current sentiment

Respond ONLY in this JSON format:
{{
  "reply": "your response to the customer",
  "sentiment": "happy|neutral|frustrated|very_frustrated",
  "escalate": false,
  "resolution_summary": "one-line summary of what was resolved (empty if not resolved)",
  "resolution_worked": true,
  "tags": ["billing", "login", "etc"]
}}
"""


async def _call_groq(messages: List[dict]) -> str:
    """Call Groq LLM API."""
    import httpx
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": LLM_MODEL,
        "messages": messages,
        "temperature": 0.4,
        "max_tokens": 600,
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=payload,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


async def _call_openai(messages: List[dict]) -> str:
    """Call OpenAI API."""
    import httpx
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": LLM_MODEL,
        "messages": messages,
        "temperature": 0.4,
        "max_tokens": 600,
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=payload,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


async def _call_llm(system: str, user_message: str) -> str:
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user_message},
    ]
    if LLM_PROVIDER == "openai":
        return await _call_openai(messages)
    return await _call_groq(messages)


def _parse_llm_response(raw: str) -> dict:
    """Safely parse LLM JSON response."""
    try:
        # Strip markdown code fences if present
        clean = raw.strip()
        if clean.startswith("```"):
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]
        return json.loads(clean.strip())
    except Exception:
        return {
            "reply": raw,
            "sentiment": "neutral",
            "escalate": False,
            "resolution_summary": "",
            "resolution_worked": False,
            "tags": [],
        }


async def handle_message(
    customer_id: str,
    customer_name: str,
    message: str,
    session_id: str,
) -> AgentResponse:
    """
    Main entry point. Called on every customer message.

    Flow:
      1. Recall customer history from Hindsight
      2. Build system prompt with memory context
      3. Call LLM for response
      4. If resolved, retain to Hindsight
      5. Return response with memory metadata for UI
    """

    # ── Step 1: Recall from Hindsight ─────────────────────────────────────
    memories = await recall_customer_history(
        customer_id=customer_id,
        current_issue=message,
        top_k=5,
    )
    memory_context = format_memories_for_prompt(memories)
    highlights = extract_memory_highlights(memories)

    # ── Step 2: Build system prompt with memory injected ──────────────────
    system = SYSTEM_PROMPT_TEMPLATE.format(
        memory_context=memory_context,
        customer_name=customer_name,
    )

    # ── Step 3: LLM call ──────────────────────────────────────────────────
    user_content = f"Customer name: {customer_name}\nMessage: {message}"
    raw_response = await _call_llm(system, user_content)
    parsed = _parse_llm_response(raw_response)

    reply = parsed.get("reply", raw_response)
    sentiment_raw = parsed.get("sentiment", "neutral")
    escalate = parsed.get("escalate", False)
    resolution_summary = parsed.get("resolution_summary", "")
    resolution_worked = parsed.get("resolution_worked", True)
    tags = parsed.get("tags", [])

    # Map string to enum
    try:
        sentiment = SentimentLevel(sentiment_raw)
    except ValueError:
        sentiment = SentimentLevel.neutral

    # Auto-escalate if very frustrated AND has multiple failed past interactions
    failed_past = sum(
        1 for m in memories
        if isinstance(m.get("content"), dict)
        and not m["content"].get("resolution_worked", True)
    )
    if failed_past >= 2 or sentiment == SentimentLevel.very_frustrated:
        escalate = True

    # ── Step 4: Retain to Hindsight (if there's a resolution) ─────────────
    if resolution_summary:
        await retain_interaction(
            customer_id=customer_id,
            customer_name=customer_name,
            issue=message[:300],
            resolution=resolution_summary,
            worked=resolution_worked,
            sentiment=sentiment,
            tags=tags,
        )

    # ── Step 5: Return ────────────────────────────────────────────────────
    return AgentResponse(
        reply=reply,
        customer_id=customer_id,
        session_id=session_id,
        memories_used=len(memories),
        memory_highlights=highlights,
        sentiment_detected=sentiment,
        escalate=escalate,
    )
