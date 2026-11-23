from typing import List
from fastapi import APIRouter, HTTPException, status
from backend.app.schemas.collection import (
    CollectionCreate, CollectionResponse, CollectionListResponse
)
from backend.app.services.document_service import get_document_service

router = APIRouter(prefix="/collections", tags=["Collections"])

@router.post("", response_model=CollectionResponse, status_code=status.HTTP_201_CREATED)
def create_collection(payload: CollectionCreate):
    """Create a new document collection."""
    doc_service = get_document_service()
    col = doc_service.create_collection(name=payload.name, description=payload.description)
    return CollectionResponse(
        id=col.id,
        name=col.name,
        description=col.description,
        created_at=col.created_at,
        document_count=col.document_count,
        chunk_count=col.chunk_count
    )

@router.get("", response_model=CollectionListResponse)
def list_collections():
    """List all available document collections."""
    doc_service = get_document_service()
    collections = doc_service.list_collections()
    items = [
        CollectionResponse(
            id=c.id,
            name=c.name,
            description=c.description,
            created_at=c.created_at,
            document_count=c.document_count,
            chunk_count=c.chunk_count
        )
        for c in collections
    ]
    return CollectionListResponse(collections=items, total=len(items))

@router.delete("/{collection_id}", status_code=status.HTTP_200_OK)
def delete_collection(collection_id: str):
    """Delete a collection and all associated documents and vector embeddings."""
    doc_service = get_document_service()
    success = doc_service.delete_collection(collection_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Collection '{collection_id}' not found."
        )
    return {"message": f"Collection '{collection_id}' deleted successfully."}
