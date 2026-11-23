import io
import pytest
import docx
from pypdf import PdfWriter
from backend.app.services.document_loader import DocumentLoaderService

def test_load_pdf_in_memory():
    # Generate a synthetic 2-page PDF
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    pdf_bytes_io = io.BytesIO()
    writer.write(pdf_bytes_io)
    pdf_bytes = pdf_bytes_io.getvalue()

    # Even if pages have no text, loader should parse without crashing
    pages = DocumentLoaderService.load_pdf(pdf_bytes, "test.pdf")
    assert isinstance(pages, list)

def test_load_docx_in_memory():
    doc = docx.Document()
    doc.add_heading("Section 1: Architecture", level=1)
    doc.add_paragraph("IntelliDocs uses a modular RAG pipeline.")
    doc.add_heading("Section 2: ChromaDB", level=2)
    doc.add_paragraph("Vector embeddings are stored locally.")

    docx_io = io.BytesIO()
    doc.save(docx_io)
    docx_bytes = docx_io.getvalue()

    pages = DocumentLoaderService.load_docx(docx_bytes, "test.docx")
    assert len(pages) >= 2
    assert "Section 1: Architecture" in pages[0].section_title
    assert "IntelliDocs" in pages[0].text
