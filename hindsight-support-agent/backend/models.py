from pydantic import BaseModel
from typing import Optional, List
from enum import Enum


class SentimentLevel(str, Enum):
    happy = "happy"
    neutral = "neutral"
    frustrated = "frustrated"
    very_frustrated = "very_frustrated"


class ChatMessage(BaseModel):
    customer_id: str
    customer_name: str
    message: str
    session_id: Optional[str] = None


class TicketMemory(BaseModel):
    ticket_id: str
    issue_summary: str
    resolution: str
    resolution_worked: bool
    sentiment: SentimentLevel
    timestamp: str
    tags: List[str] = []


class AgentResponse(BaseModel):
    reply: str
    customer_id: str
    session_id: str
    memories_used: int
    memory_highlights: List[str] = []
    sentiment_detected: SentimentLevel
    escalate: bool = False
