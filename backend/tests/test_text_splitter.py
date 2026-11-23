import pytest
from backend.app.services.document_loader import DocumentPage
from backend.app.services.text_splitter import TextSplitterService

def test_chunking_with_metadata_propagation():
    splitter = TextSplitterService(chunk_size=100, chunk_overlap=20)
    pages = [
        DocumentPage(
            text="First long paragraph demonstrating recursive splitting logic across sentences. " * 5,
            page_number=1,
            section_title="Introduction"
        ),
        DocumentPage(
            text="Second page content covering retrieval and generation techniques. " * 5,
            page_number=2,
            section_title="Retrieval"
        )
    ]

    chunks = splitter.split_pages(
        pages=pages,
        document_id="doc_123",
        document_name="sample.pdf",
        collection_id="test_coll",
        file_type="pdf"
    )

    assert len(chunks) > 2
    for c in chunks:
        assert c.document_id == "doc_123"
        assert c.document_name == "sample.pdf"
        assert c.collection_id == "test_coll"
        assert c.chunk_id.startswith("doc_123_")
        assert c.page_number in (1, 2)
        assert c.char_count > 0
