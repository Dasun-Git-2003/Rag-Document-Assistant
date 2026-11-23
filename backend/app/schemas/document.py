from typing import Optional, List, Dict, Any
from pydantic import BaseModel

class DocumentResponse(BaseModel):
    id: str
    filename: str
    original_filename: str
    file_type: str
    file_size_bytes: int
    collection_id: str
    upload_timestamp: str
    total_pages: Optional[int] = None
    total_chunks: int
    status: str
    error_message: Optional[str] = None

class DocumentUploadResponse(BaseModel):
    document: DocumentResponse
    message: str

class DocumentListResponse(BaseModel):
    documents: List[DocumentResponse]
    total: int

class ChunkDetail(BaseModel):
    chunk_id: str
    document_id: str
    document_name: str
    page_number: Optional[int]
    section_title: Optional[str]
    content: str
    char_count: int
