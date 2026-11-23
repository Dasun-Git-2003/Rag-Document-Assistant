from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from backend.app.core.config import settings
from backend.app.core.logging import setup_logging, logger
from backend.app.api.routes import health, collections, documents, chat
from backend.app.services.embedding_service import get_embedding_service
from backend.app.services.vector_store import get_vector_store

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    setup_logging()
    logger.info("Initializing IntelliDocs Application...")
    try:
        # Pre-warm embedding service & ChromaDB client
        get_embedding_service()
        get_vector_store()
        logger.info("Vector database & embedding service pre-warmed successfully.")
    except Exception as e:
        logger.warning(f"Startup warning during pre-warming: {e}")
    yield
    # Shutdown actions
    logger.info("Shutting down IntelliDocs Application.")

app = FastAPI(
    title="IntelliDocs - AI-Powered RAG Document Assistant API",
    description="Enterprise-grade RAG backend with semantic vector search, BM25 hybrid retrieval, cross-encoder re-ranking, and grounded Google Gemini answers.",
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local development and docker
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(health.router, prefix=settings.API_V1_PREFIX)
app.include_router(collections.router, prefix=settings.API_V1_PREFIX)
app.include_router(documents.router, prefix=settings.API_V1_PREFIX)
app.include_router(chat.router, prefix=settings.API_V1_PREFIX)

@app.get("/")
def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "online",
        "docs": "/docs"
    }
