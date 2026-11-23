from typing import List, Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from backend.app.schemas.document import (
    DocumentResponse, DocumentUploadResponse, DocumentListResponse
)
from backend.app.services.document_service import get_document_service

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    collection_id: str = Form("default"),
    chunk_size: Optional[int] = Form(None),
    chunk_overlap: Optional[int] = Form(None)
):
    """Upload and process a PDF or DOCX document with text extraction, chunking, and embedding."""
    doc_service = get_document_service()
    doc_meta = await doc_service.process_and_upload(
        file=file,
        collection_id=collection_id,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )

    doc_resp = DocumentResponse(
        id=doc_meta.id,
        filename=doc_meta.filename,
        original_filename=doc_meta.original_filename,
        file_type=doc_meta.file_type,
        file_size_bytes=doc_meta.file_size_bytes,
        collection_id=doc_meta.collection_id,
        upload_timestamp=doc_meta.upload_timestamp,
        total_pages=doc_meta.total_pages,
        total_chunks=doc_meta.total_chunks,
        status=doc_meta.status,
        error_message=doc_meta.error_message
    )

    return DocumentUploadResponse(
        document=doc_resp,
        message=f"Document '{doc_meta.original_filename}' uploaded and indexed into {doc_meta.total_chunks} chunks."
    )

@router.get("", response_model=DocumentListResponse)
def list_documents(collection_id: Optional[str] = None):
    """List uploaded documents, optionally filtered by collection ID."""
    doc_service = get_document_service()
    docs = doc_service.list_documents(collection_id=collection_id)
    items = [
        DocumentResponse(
            id=d.id,
            filename=d.filename,
            original_filename=d.original_filename,
            file_type=d.file_type,
            file_size_bytes=d.file_size_bytes,
            collection_id=d.collection_id,
            upload_timestamp=d.upload_timestamp,
            total_pages=d.total_pages,
            total_chunks=d.total_chunks,
            status=d.status,
            error_message=d.error_message
        )
        for d in docs
    ]
    return DocumentListResponse(documents=items, total=len(items))

@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: str):
    """Retrieve details for a specific uploaded document."""
    doc_service = get_document_service()
    d = doc_service.get_document(document_id)
    if not d:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document '{document_id}' not found."
        )
    return DocumentResponse(
        id=d.id,
        filename=d.filename,
        original_filename=d.original_filename,
        file_type=d.file_type,
        file_size_bytes=d.file_size_bytes,
        collection_id=d.collection_id,
        upload_timestamp=d.upload_timestamp,
        total_pages=d.total_pages,
        total_chunks=d.total_chunks,
        status=d.status,
        error_message=d.error_message
    )

@router.delete("/{document_id}", status_code=status.HTTP_200_OK)
def delete_document(document_id: str):
    """Delete a document and remove all its vector embeddings from ChromaDB."""
    doc_service = get_document_service()
    success = doc_service.delete_document(document_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document '{document_id}' not found."
        )
    return {"message": f"Document '{document_id}' and all associated vector embeddings deleted."}
