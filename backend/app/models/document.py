from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class ChunkMetadata(BaseModel):
    chunk_id: str
    document_id: str
    document_name: str
    page_number: Optional[int] = None
    section_title: Optional[str] = None
    file_type: str
    upload_timestamp: str
    collection_id: str
    char_count: int = 0
    token_count_approx: int = 0

class DocumentMetadata(BaseModel):
    id: str
    filename: str
    original_filename: str
    file_type: str  # "pdf" or "docx"
    file_size_bytes: int
    content_hash: str
    collection_id: str
    upload_timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    total_pages: Optional[int] = None
    total_chunks: int = 0
    status: str = "indexed"  # "indexing", "indexed", "failed"
    error_message: Optional[str] = None
    extra_metadata: Dict[str, Any] = Field(default_factory=dict)
