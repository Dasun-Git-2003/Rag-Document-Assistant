from typing import Any, Dict, Optional
from pydantic import BaseModel

class HealthResponse(BaseModel):
    status: str
    version: str
    gemini_configured: bool
    embedding_model: str
    embedding_dimension: int
    chromadb_status: str
    total_collections: int
    total_documents: int

class StatsResponse(BaseModel):
    total_documents: int
    total_chunks: int
    total_collections: int
    total_conversations: int
    embedding_model: str
    embedding_dimension: int
    reranker_model: str
    upload_storage_mb: float

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    code: Optional[str] = None
