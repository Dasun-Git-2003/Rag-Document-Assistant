import os
from typing import Any, Dict, List, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.services.text_splitter import TextChunk


class VectorStoreService:
    _instance: Optional["VectorStoreService"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VectorStoreService, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        os.makedirs(settings.CHROMA_PERSIST_DIRECTORY, exist_ok=True)
        logger.info(f"Initializing ChromaDB PersistentClient at {settings.CHROMA_PERSIST_DIRECTORY}")
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIRECTORY,
            settings=ChromaSettings(anonymized_telemetry=False, allow_reset=True),
        )

    def _get_collection_name(self, collection_id: str) -> str:
        # ChromaDB requires 3-63 chars, alphanumeric with hyphens/underscores
        clean = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in collection_id)
        if len(clean) < 3:
            clean = f"col_{clean}"
        return clean[:63]

    def get_or_create_collection(self, collection_id: str):
        col_name = self._get_collection_name(collection_id)
        return self.client.get_or_create_collection(
            name=col_name, metadata={"collection_id": collection_id, "hnsw:space": "cosine"}
        )

    def add_chunks(self, chunks: List[TextChunk], embeddings: List[List[float]], collection_id: str):
        """Add text chunks and corresponding embeddings into ChromaDB."""
        if not chunks:
            return

        collection = self.get_or_create_collection(collection_id)
        ids = [c.chunk_id for c in chunks]
        documents = [c.text for c in chunks]
        metadatas = [c.to_metadata() for c in chunks]

        # ChromaDB allows max batch size of 5000
        batch_size = 500
        for i in range(0, len(chunks), batch_size):
            batch_ids = ids[i : i + batch_size]
            batch_docs = documents[i : i + batch_size]
            batch_metas = metadatas[i : i + batch_size]
            batch_embs = embeddings[i : i + batch_size]

            collection.upsert(ids=batch_ids, documents=batch_docs, metadatas=batch_metas, embeddings=batch_embs)
        logger.info(f"Upserted {len(chunks)} chunks into ChromaDB collection '{collection_id}'.")

    def similarity_search(
        self, query_embedding: List[float], collection_id: str, top_k: int = 5, document_ids: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve most similar chunks using cosine distance from ChromaDB."""
        try:
            col_name = self._get_collection_name(collection_id)
            # Check if collection exists
            existing_cols = [c.name for c in self.client.list_collections()]
            if col_name not in existing_cols:
                logger.info(f"Collection '{collection_id}' does not exist in ChromaDB yet.")
                return []

            collection = self.client.get_collection(col_name)
            count = collection.count()
            if count == 0:
                return []

            n_results = min(top_k, count)

            # Metadata filter
            where_clause = None
            if document_ids:
                if len(document_ids) == 1:
                    where_clause = {"document_id": document_ids[0]}
                else:
                    where_clause = {"document_id": {"$in": document_ids}}

            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where_clause,
                include=["documents", "metadatas", "distances"],
            )

            retrieved = []
            if results and results.get("ids") and results["ids"][0]:
                for idx in range(len(results["ids"][0])):
                    chunk_id = results["ids"][0][idx]
                    doc_text = results["documents"][0][idx]
                    meta = results["metadatas"][0][idx]
                    # Chroma returns cosine distance in [0, 2] for cosine metric
                    # Cosine similarity = 1 - distance
                    distance = results["distances"][0][idx] if results.get("distances") else 0.0
                    similarity = max(0.0, min(1.0, 1.0 - distance))

                    retrieved.append(
                        {
                            "chunk_id": chunk_id,
                            "content": doc_text,
                            "metadata": meta,
                            "score": similarity,
                            "retrieval_method": "dense",
                        }
                    )
            return retrieved
        except Exception as e:
            logger.error(f"Error querying ChromaDB: {str(e)}")
            return []

    def get_all_chunks_in_collection(self, collection_id: str) -> List[Dict[str, Any]]:
        """Retrieve all chunks in a collection for sparse indexing (BM25) and inspection."""
        col_name = self._get_collection_name(collection_id)
        existing = [c.name for c in self.client.list_collections()]
        if col_name not in existing:
            return []

        collection = self.client.get_collection(col_name)
        count = collection.count()
        if count == 0:
            return []

        data = collection.get(include=["documents", "metadatas"])
        chunks = []
        if data and data.get("ids"):
            for idx in range(len(data["ids"])):
                chunks.append(
                    {
                        "chunk_id": data["ids"][idx],
                        "content": data["documents"][idx],
                        "metadata": data["metadatas"][idx],
                    }
                )
        return chunks

    def delete_document_vectors(self, document_id: str, collection_id: str) -> int:
        """Delete all vectors associated with a document_id."""
        col_name = self._get_collection_name(collection_id)
        existing = [c.name for c in self.client.list_collections()]
        if col_name not in existing:
            return 0

        collection = self.client.get_collection(col_name)
        # Fetch chunk ids with this document_id
        res = collection.get(where={"document_id": document_id})
        ids_to_del = res.get("ids", [])
        if ids_to_del:
            collection.delete(ids=ids_to_del)
            logger.info(f"Deleted {len(ids_to_del)} vectors for document '{document_id}'")
        return len(ids_to_del)

    def delete_collection(self, collection_id: str) -> bool:
        """Delete an entire collection from ChromaDB."""
        col_name = self._get_collection_name(collection_id)
        try:
            self.client.delete_collection(col_name)
            logger.info(f"Deleted ChromaDB collection '{col_name}'")
            return True
        except Exception as e:
            logger.warning(f"Could not delete collection {col_name}: {e}")
            return False


def get_vector_store() -> VectorStoreService:
    return VectorStoreService()
