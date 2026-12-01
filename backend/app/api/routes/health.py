import os

from fastapi import APIRouter

from backend.app.core.config import settings
from backend.app.schemas.common import HealthResponse, StatsResponse
from backend.app.services.conversation_service import get_conversation_service
from backend.app.services.document_service import get_document_service
from backend.app.services.vector_store import get_vector_store

router = APIRouter(tags=["System"])


@router.get("/health", response_model=HealthResponse)
def get_health():
    """Health check endpoint checking ChromaDB and configuration status."""
    doc_service = get_document_service()
    vector_store = get_vector_store()

    chroma_ok = "healthy"
    try:
        vector_store.client.heartbeat()
    except Exception as e:
        chroma_ok = f"error: {str(e)}"

    collections = doc_service.list_collections()
    documents = doc_service.list_documents()

    gemini_ready = bool(settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here")

    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
        gemini_configured=gemini_ready,
        embedding_model=settings.EMBEDDING_MODEL_NAME,
        embedding_dimension=settings.EMBEDDING_DIMENSION,
        chromadb_status=chroma_ok,
        total_collections=len(collections),
        total_documents=len(documents),
    )


@router.get("/stats", response_model=StatsResponse)
def get_system_stats():
    """System statistics including total chunks, storage used, and model info."""
    doc_service = get_document_service()
    conv_service = get_conversation_service()

    docs = doc_service.list_documents()
    cols = doc_service.list_collections()
    convs = conv_service.list_conversations()

    total_chunks = sum(d.total_chunks for d in docs)

    # Compute upload folder size
    storage_bytes = 0
    if os.path.exists(settings.UPLOAD_DIRECTORY):
        for f in os.listdir(settings.UPLOAD_DIRECTORY):
            fp = os.path.join(settings.UPLOAD_DIRECTORY, f)
            if os.path.isfile(fp):
                storage_bytes += os.path.getsize(fp)

    storage_mb = round(storage_bytes / (1024 * 1024), 2)

    return StatsResponse(
        total_documents=len(docs),
        total_chunks=total_chunks,
        total_collections=len(cols),
        total_conversations=len(convs),
        embedding_model=settings.EMBEDDING_MODEL_NAME,
        embedding_dimension=settings.EMBEDDING_DIMENSION,
        reranker_model=(
            settings.RERANKER_MODEL_NAME if settings.ENABLE_RERANKING else "Disabled (low-memory mode)"
        ),
        upload_storage_mb=storage_mb,
    )
