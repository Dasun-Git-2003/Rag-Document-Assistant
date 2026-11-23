from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class Collection(BaseModel):
    id: str
    name: str
    description: Optional[str] = ""
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    document_count: int = 0
    chunk_count: int = 0
    metadata: Dict[str, Any] = Field(default_factory=dict)
