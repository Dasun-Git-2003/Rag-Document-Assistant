from typing import List, Dict, Any, Optional
from typing_extensions import TypedDict
from backend.app.schemas.chat import CitationSchema, RetrievedSourceSchema

class RAGAgentState(TypedDict):
    question: str
    collection_id: str
    conversation_history: List[Dict[str, str]]
    rewritten_query: str
    question_category: str  # "factual", "summarization", "out_of_scope", "conversational"
    retrieved_chunks: List[Dict[str, Any]]
    evaluation_score: float  # [0.0, 1.0]
    is_relevant: bool
    retry_count: int
    max_retries: int
    context_text: str
    available_citations: List[Dict[str, Any]]
    answer: str
    citations: List[Dict[str, Any]]
    error: Optional[str]
