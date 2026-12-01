from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.routes import chat, collections, documents, health
from backend.app.core.config import settings
from backend.app.core.logging import logger, setup_logging
from backend.app.services.vector_store import get_vector_store


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    setup_logging()
    logger.info("Initializing IntelliDocs Application...")
    try:
        # Initialize local vector storage without loading ML models into memory.
        get_vector_store()
        logger.info("Vector database initialized successfully.")
    except Exception as e:
        logger.warning(f"Startup warning during pre-warming: {e}")
    yield
    # Shutdown actions
    logger.info("Shutting down IntelliDocs Application.")


app = FastAPI(
    title="IntelliDocs - AI-Powered RAG Document Assistant API",
    description=(
        "RAG backend with Google-hosted embeddings, BM25 hybrid retrieval, and grounded Google Gemini answers. "
        "Optional local cross-encoder re-ranking is disabled by default."
    ),
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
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
    return {"app": settings.APP_NAME, "version": settings.APP_VERSION, "status": "online", "docs": "/docs"}
