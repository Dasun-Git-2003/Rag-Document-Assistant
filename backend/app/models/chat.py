from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class Citation(BaseModel):
    citation_id: int  # 1, 2, 3...
    document_id: str
    document_name: str
    page_number: Optional[int] = None
    section_title: Optional[str] = None
    chunk_id: str
    snippet: str
    relevance_score: Optional[float] = None


class Message(BaseModel):
    id: str
    role: str  # "user" | "assistant" | "system"
    content: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    citations: List[Citation] = Field(default_factory=list)
    retrieved_sources: List[Dict[str, Any]] = Field(default_factory=list)
    confidence_info: Optional[Dict[str, Any]] = None


class Conversation(BaseModel):
    id: str
    title: str
    collection_id: str
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    messages: List[Message] = Field(default_factory=list)
