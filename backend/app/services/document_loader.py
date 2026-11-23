import io
from pathlib import Path
from typing import List, Optional

import docx
import pypdf

from backend.app.core.logging import logger
from backend.app.utils.text_utils import clean_text


class DocumentPage:
    def __init__(self, text: str, page_number: Optional[int] = None, section_title: Optional[str] = None):
        self.text = text
        self.page_number = page_number
        self.section_title = section_title


class DocumentLoaderService:
    @staticmethod
    def load_pdf(file_bytes: bytes, filename: str) -> List[DocumentPage]:
        """Extract text page-by-page from PDF."""
        pages = []
        try:
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            total_pages = len(reader.pages)
            logger.info(f"Loading PDF '{filename}' with {total_pages} pages")

            for page_idx, page in enumerate(reader.pages):
                extracted = page.extract_text() or ""
                cleaned = clean_text(extracted)
                if cleaned:
                    pages.append(
                        DocumentPage(text=cleaned, page_number=page_idx + 1, section_title=f"Page {page_idx + 1}")
                    )
        except Exception as e:
            logger.error(f"Failed to read PDF '{filename}': {str(e)}")
            raise ValueError(f"Error parsing PDF '{filename}': {str(e)}")

        if not pages:
            logger.warning(f"PDF '{filename}' contained no extractable text.")
        return pages

    @staticmethod
    def load_docx(file_bytes: bytes, filename: str) -> List[DocumentPage]:
        """Extract sections and paragraphs from Word document preserving headings."""
        pages = []
        try:
            doc = docx.Document(io.BytesIO(file_bytes))
            current_section = "General"
            current_paragraphs: List[str] = []
            section_index = 1

            for para in doc.paragraphs:
                text = para.text.strip()
                if not text:
                    continue

                # Check if paragraph is a heading
                style_name = para.style.name.lower() if para.style else ""
                if "heading" in style_name or "title" in style_name:
                    # Flush previous section
                    if current_paragraphs:
                        section_text = clean_text("\n".join(current_paragraphs))
                        if section_text:
                            pages.append(
                                DocumentPage(
                                    text=section_text,
                                    page_number=None,
                                    section_title=f"Section {section_index}: {current_section}",
                                )
                            )
                            section_index += 1
                        current_paragraphs = []
                    current_section = text
                else:
                    current_paragraphs.append(text)

            # Flush final section
            if current_paragraphs:
                section_text = clean_text("\n".join(current_paragraphs))
                if section_text:
                    pages.append(
                        DocumentPage(
                            text=section_text,
                            page_number=None,
                            section_title=f"Section {section_index}: {current_section}",
                        )
                    )

            # Also inspect tables in DOCX
            for t_idx, table in enumerate(doc.tables):
                table_lines = []
                for row in table.rows:
                    cells = [c.text.strip() for c in row.cells]
                    table_lines.append(" | ".join(cells))
                if table_lines:
                    pages.append(
                        DocumentPage(
                            text=clean_text("\n".join(table_lines)),
                            page_number=None,
                            section_title=f"Table {t_idx + 1}",
                        )
                    )

        except Exception as e:
            logger.error(f"Failed to read DOCX '{filename}': {str(e)}")
            raise ValueError(f"Error parsing Word document '{filename}': {str(e)}")

        return pages

    @classmethod
    def load_document(cls, file_bytes: bytes, filename: str) -> List[DocumentPage]:
        ext = Path(filename).suffix.lower()
        if ext == ".pdf":
            return cls.load_pdf(file_bytes, filename)
        elif ext == ".docx":
            return cls.load_docx(file_bytes, filename)
        else:
            raise ValueError(f"Unsupported format: {ext}")
