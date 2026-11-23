from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class CollectionCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(default="", max_length=500)

class CollectionResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    created_at: str
    document_count: int
    chunk_count: int

class CollectionListResponse(BaseModel):
    collections: List[CollectionResponse]
    total: int
