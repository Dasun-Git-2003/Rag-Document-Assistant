import pytest
from backend.app.schemas.chat import CitationSchema
from backend.app.services.citation_service import CitationService

def test_citation_validation_and_cleaning():
    available_citations = [
        CitationSchema(
            citation_id=1,
            document_id="doc1",
            document_name="Paper_A.pdf",
            page_number=4,
            chunk_id="c1",
            snippet="Supervised learning uses labeled training data."
        ),
        CitationSchema(
            citation_id=2,
            document_id="doc2",
            document_name="Paper_B.pdf",
            page_number=10,
            chunk_id="c2",
            snippet="Unsupervised learning finds hidden patterns."
        )
    ]

    # Model generates citation [1] and hallucinated [99]
    answer = "Supervised learning requires labeled data [1]. Other ungrounded claim [99]."

    cleaned, active = CitationService.validate_and_filter_citations(answer, available_citations)

    # Hallucinated [99] should be stripped
    assert "[99]" not in cleaned
    assert "[1]" in cleaned
    assert len(active) == 1
    assert active[0].citation_id == 1
    assert active[0].document_name == "Paper_A.pdf"
