import re
from typing import Any, Dict, List, Tuple

from backend.app.core.logging import logger
from backend.app.schemas.chat import CitationSchema


class CitationService:
    @staticmethod
    def format_sources_for_context(retrieved_chunks: List[Dict[str, Any]]) -> Tuple[str, List[CitationSchema]]:
        """Format retrieved chunks into numbered source blocks for the prompt and prepare citation records."""
        context_blocks = []
        citations_lookup = []

        for idx, chunk in enumerate(retrieved_chunks):
            citation_num = idx + 1
            meta = chunk.get("metadata", {})
            doc_name = meta.get("document_name", "Unknown Document")
            doc_id = meta.get("document_id", "")
            page_num = meta.get("page_number")
            section_title = meta.get("section_title")
            chunk_id = chunk.get("chunk_id", f"c_{idx}")
            content = chunk.get("content", "").strip()

            page_info = f", Page {page_num}" if page_num and page_num > 0 else ""
            section_info = f", {section_title}" if section_title and not page_info else ""

            header = f"[Source {citation_num}: {doc_name}{page_info}{section_info}]"
            context_blocks.append(f"{header}\n{content}\n")

            snippet = content[:280] + ("..." if len(content) > 280 else "")

            citations_lookup.append(
                CitationSchema(
                    citation_id=citation_num,
                    document_id=doc_id,
                    document_name=doc_name,
                    page_number=page_num if page_num and page_num > 0 else None,
                    section_title=section_title,
                    chunk_id=chunk_id,
                    snippet=snippet,
                    relevance_score=chunk.get("score"),
                )
            )

        formatted_context = "\n---\n".join(context_blocks)
        return formatted_context, citations_lookup

    @staticmethod
    def validate_and_filter_citations(
        answer_text: str, available_citations: List[CitationSchema]
    ) -> Tuple[str, List[CitationSchema]]:
        """Find [1]-style citations, validate them, and remove hallucinated citations."""
        # Find all [X] patterns where X is an integer
        referenced_ids = set()
        for match in re.finditer(r"\[(\d+)\]", answer_text):
            try:
                referenced_ids.add(int(match.group(1)))
            except ValueError:
                continue

        valid_ids = {c.citation_id for c in available_citations}
        invalid_ids = referenced_ids - valid_ids

        # If LLM generated [99] which doesn't exist, remove or replace it
        cleaned_answer = answer_text
        if invalid_ids:
            logger.warning(f"Detected hallucinated citation IDs in answer: {invalid_ids}")
            for inv in invalid_ids:
                cleaned_answer = re.sub(rf"\[{inv}\]", "", cleaned_answer)

        # Only return citations that were actually referenced in the answer
        active_citations = [
            c for c in available_citations if c.citation_id in referenced_ids and c.citation_id in valid_ids
        ]

        # If answer referenced none or context was empty, active_citations can be empty or fallback
        return cleaned_answer.strip(), active_citations


def get_citation_service() -> CitationService:
    return CitationService()
