from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class CitationSchema(BaseModel):
    citation_id: int
    document_id: str
    document_name: str
    page_number: Optional[int] = None
    section_title: Optional[str] = None
    chunk_id: str
    snippet: str
    relevance_score: Optional[float] = None


class RetrievedSourceSchema(BaseModel):
    chunk_id: str
    document_id: str
    document_name: str
    page_number: Optional[int] = None
    section_title: Optional[str] = None
    content: str
    score: float
    retrieval_method: str = "dense"  # "dense", "bm25", "hybrid", "reranked"


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    collection_id: str = "default"
    conversation_id: Optional[str] = None
    document_ids: Optional[List[str]] = None  # Optional filter for specific docs
    top_k: Optional[int] = Field(default=5, ge=1, le=20)
    enable_hybrid: Optional[bool] = True
    enable_reranking: Optional[bool] = False
    use_agent_workflow: Optional[bool] = False


class ChatResponse(BaseModel):
    answer: str
    conversation_id: str
    citations: List[CitationSchema]
    retrieved_sources: List[RetrievedSourceSchema]
    relevance_info: Dict[str, Any]
    used_workflow: str = "standard_rag"  # "standard_rag" | "langgraph_agent"


class MessageSchema(BaseModel):
    id: str
    role: str
    content: str
    timestamp: str
    citations: List[CitationSchema] = Field(default_factory=list)
    retrieved_sources: List[RetrievedSourceSchema] = Field(default_factory=list)


class ConversationDetailResponse(BaseModel):
    id: str
    title: str
    collection_id: str
    created_at: str
    updated_at: str
    messages: List[MessageSchema]


class ConversationSummaryResponse(BaseModel):
    id: str
    title: str
    collection_id: str
    created_at: str
    updated_at: str
    message_count: int


class ConversationListResponse(BaseModel):
    conversations: List[ConversationSummaryResponse]
    total: int
