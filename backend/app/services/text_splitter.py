import uuid
from typing import List, Dict, Any, Optional
from langchain_text_splitters import RecursiveCharacterTextSplitter
from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.services.document_loader import DocumentPage


class TextChunk:
    def __init__(
        self,
        chunk_id: str,
        text: str,
        document_id: str,
        document_name: str,
        collection_id: str,
        file_type: str,
        page_number: Optional[int],
        section_title: Optional[str],
        chunk_index: int
    ):
        self.chunk_id = chunk_id
        self.text = text
        self.document_id = document_id
        self.document_name = document_name
        self.collection_id = collection_id
        self.file_type = file_type
        self.page_number = page_number
        self.section_title = section_title
        self.chunk_index = chunk_index
        self.char_count = len(text)
        self.token_count_approx = len(text.split())

    def to_metadata(self) -> Dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "document_id": self.document_id,
            "document_name": self.document_name,
            "collection_id": self.collection_id,
            "file_type": self.file_type,
            "page_number": self.page_number if self.page_number is not None else -1,
            "section_title": self.section_title or "",
            "chunk_index": self.chunk_index,
            "char_count": self.char_count,
            "token_count_approx": self.token_count_approx
        }


class TextSplitterService:
    def __init__(
        self,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None
    ):
        self.chunk_size = chunk_size or settings.DEFAULT_CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.DEFAULT_CHUNK_OVERLAP
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", ". ", "? ", "! ", " ", ""],
            keep_separator=True
        )

    def split_pages(
        self,
        pages: List[DocumentPage],
        document_id: str,
        document_name: str,
        collection_id: str,
        file_type: str
    ) -> List[TextChunk]:
        """Split document pages into sized chunks preserving page/section metadata."""
        chunks: List[TextChunk] = []
        global_chunk_idx = 0

        for page in pages:
            raw_text = page.text.strip()
            if not raw_text:
                continue

            sub_chunks = self.splitter.split_text(raw_text)
            for sub_text in sub_chunks:
                clean_sub = sub_text.strip()
                if not clean_sub:
                    continue

                chunk_id = f"{document_id}_c{global_chunk_idx}_{uuid.uuid4().hex[:6]}"
                chunk = TextChunk(
                    chunk_id=chunk_id,
                    text=clean_sub,
                    document_id=document_id,
                    document_name=document_name,
                    collection_id=collection_id,
                    file_type=file_type,
                    page_number=page.page_number,
                    section_title=page.section_title,
                    chunk_index=global_chunk_idx
                )
                chunks.append(chunk)
                global_chunk_idx += 1

        logger.info(
            f"Split document '{document_name}' into {len(chunks)} chunks "
            f"(chunk_size={self.chunk_size}, overlap={self.chunk_overlap})"
        )
        return chunks
