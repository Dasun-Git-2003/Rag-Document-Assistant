import os
import json
import uuid
from pathlib import Path
from typing import List, Dict, Optional
from fastapi import UploadFile, HTTPException, status
from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.core.security import sanitize_filename, validate_file_upload
from backend.app.utils.file_validation import validate_magic_bytes
from backend.app.utils.text_utils import compute_hash
from backend.app.models.document import DocumentMetadata
from backend.app.models.collection import Collection
from backend.app.services.document_loader import DocumentLoaderService
from backend.app.services.text_splitter import TextSplitterService
from backend.app.services.embedding_service import get_embedding_service
from backend.app.services.vector_store import get_vector_store


class DocumentService:
    _instance: Optional["DocumentService"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DocumentService, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        self.docs_meta_path = os.path.join(settings.METADATA_DIRECTORY, "documents.json")
        self.cols_meta_path = os.path.join(settings.METADATA_DIRECTORY, "collections.json")
        self._documents: Dict[str, DocumentMetadata] = {}
        self._collections: Dict[str, Collection] = {}
        self._load_metadata()

        # Ensure default collection exists
        if "default" not in self._collections:
            self._collections["default"] = Collection(
                id="default",
                name="Default Collection",
                description="Default workspace collection for uploaded documents."
            )
            self._save_collections()

    def _load_metadata(self):
        if os.path.exists(self.docs_meta_path):
            try:
                with open(self.docs_meta_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for k, v in data.items():
                        self._documents[k] = DocumentMetadata(**v)
            except Exception as e:
                logger.error(f"Error loading document metadata: {e}")

        if os.path.exists(self.cols_meta_path):
            try:
                with open(self.cols_meta_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for k, v in data.items():
                        self._collections[k] = Collection(**v)
            except Exception as e:
                logger.error(f"Error loading collection metadata: {e}")

    def _save_documents(self):
        try:
            with open(self.docs_meta_path, "w", encoding="utf-8") as f:
                json.dump({k: v.model_dump() for k, v in self._documents.items()}, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving document metadata: {e}")

    def _save_collections(self):
        try:
            with open(self.cols_meta_path, "w", encoding="utf-8") as f:
                json.dump({k: v.model_dump() for k, v in self._collections.items()}, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving collection metadata: {e}")

    # Collection methods
    def create_collection(self, name: str, description: Optional[str] = "") -> Collection:
        cid = str(uuid.uuid4())[:8]
        col = Collection(id=cid, name=name, description=description or "")
        self._collections[cid] = col
        self._save_collections()
        logger.info(f"Created collection '{name}' with id '{cid}'")
        return col

    def list_collections(self) -> List[Collection]:
        # Update counts
        for cid, col in self._collections.items():
            docs = [d for d in self._documents.values() if d.collection_id == cid]
            col.document_count = len(docs)
            col.chunk_count = sum(d.total_chunks for d in docs)
        return list(self._collections.values())

    def get_collection(self, collection_id: str) -> Optional[Collection]:
        return self._collections.get(collection_id)

    def delete_collection(self, collection_id: str) -> bool:
        if collection_id == "default":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The default collection cannot be deleted."
            )
        if collection_id not in self._collections:
            return False

        # Delete all documents in this collection
        docs_to_delete = [d.id for d in self._documents.values() if d.collection_id == collection_id]
        for did in docs_to_delete:
            self.delete_document(did)

        # Delete from ChromaDB
        vector_store = get_vector_store()
        vector_store.delete_collection(collection_id)

        del self._collections[collection_id]
        self._save_collections()
        logger.info(f"Deleted collection '{collection_id}' and all its associated documents.")
        return True

    # Document methods
    def list_documents(self, collection_id: Optional[str] = None) -> List[DocumentMetadata]:
        docs = list(self._documents.values())
        if collection_id:
            docs = [d for d in docs if d.collection_id == collection_id]
        # Sort by timestamp descending
        docs.sort(key=lambda x: x.upload_timestamp, reverse=True)
        return docs

    def get_document(self, document_id: str) -> Optional[DocumentMetadata]:
        return self._documents.get(document_id)

    async def process_and_upload(
        self,
        file: UploadFile,
        collection_id: str = "default",
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None
    ) -> DocumentMetadata:
        """Validate, store, extract, chunk, embed, and index a document."""
        # Ensure collection exists
        if collection_id not in self._collections:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection '{collection_id}' does not exist."
            )

        raw_filename = file.filename or "uploaded_file"
        clean_name = sanitize_filename(raw_filename)
        ext = Path(clean_name).suffix.lower().replace(".", "")

        # Read file contents
        content = await file.read()
        file_size = len(content)

        # 1. Validation: Size & Extension
        validate_file_upload(clean_name, file.content_type or "", file_size)

        # 2. Validation: Magic Bytes
        is_valid, msg = validate_magic_bytes(content, clean_name)
        if not is_valid:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)

        # 3. Duplicate check in the same collection
        content_hash = compute_hash(content)
        for existing in self._documents.values():
            if existing.collection_id == collection_id and existing.content_hash == content_hash:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=(
                        f"Duplicate document: '{existing.original_filename}' with identical content "
                        "already exists in this collection."
                    ))

        # 4. Generate Document ID and Save file to disk
        doc_id = str(uuid.uuid4())
        saved_filename = f"{doc_id}_{clean_name}"
        saved_path = os.path.join(settings.UPLOAD_DIRECTORY, saved_filename)
        with open(saved_path, "wb") as f:
            f.write(content)

        # 5. Extract text
        try:
            pages = DocumentLoaderService.load_document(content, clean_name)
            if not pages:
                raise ValueError("No extractable text found in document.")
        except Exception as e:
            if os.path.exists(saved_path):
                os.remove(saved_path)
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Document parsing failed: {str(e)}"
            )

        total_pages = len(pages) if ext == "pdf" else None

        # 6. Chunk text
        splitter = TextSplitterService(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        chunks = splitter.split_pages(
            pages=pages,
            document_id=doc_id,
            document_name=clean_name,
            collection_id=collection_id,
            file_type=ext
        )

        if not chunks:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Text chunking resulted in 0 usable chunks."
            )

        # 7. Generate embeddings
        embedding_service = get_embedding_service()
        chunk_texts = [c.text for c in chunks]
        embeddings = embedding_service.embed_texts(chunk_texts)

        # 8. Index into ChromaDB
        vector_store = get_vector_store()
        vector_store.add_chunks(chunks=chunks, embeddings=embeddings, collection_id=collection_id)

        # 9. Save document metadata
        doc_meta = DocumentMetadata(
            id=doc_id,
            filename=saved_filename,
            original_filename=clean_name,
            file_type=ext,
            file_size_bytes=file_size,
            content_hash=content_hash,
            collection_id=collection_id,
            total_pages=total_pages,
            total_chunks=len(chunks),
            status="indexed"
        )
        self._documents[doc_id] = doc_meta
        self._save_documents()

        logger.info(f"Successfully processed and indexed document '{clean_name}' ({len(chunks)} chunks)")
        return doc_meta

    def delete_document(self, document_id: str) -> bool:
        doc = self._documents.get(document_id)
        if not doc:
            return False

        # 1. Delete Chroma vectors
        vector_store = get_vector_store()
        vector_store.delete_document_vectors(document_id, doc.collection_id)

        # 2. Delete file on disk
        file_path = os.path.join(settings.UPLOAD_DIRECTORY, doc.filename)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception as e:
                logger.warning(f"Failed to delete file {file_path}: {e}")

        # 3. Remove metadata
        del self._documents[document_id]
        self._save_documents()
        logger.info(f"Deleted document '{document_id}' ({doc.original_filename})")
        return True


def get_document_service() -> DocumentService:
    return DocumentService()
