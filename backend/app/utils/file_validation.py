import io
import zipfile
from typing import Tuple


def validate_magic_bytes(content: bytes, filename: str) -> Tuple[bool, str]:
    """Validate file content using magic bytes to prevent renamed malicious files."""
    if len(content) < 4:
        return False, "File is too short to be a valid document."

    # PDF validation
    if filename.lower().endswith(".pdf"):
        if not content.startswith(b"%PDF"):
            return False, "File header does not match a valid PDF specification."
        return True, "Valid PDF"

    # DOCX validation (ZIP archive containing word/document.xml or [Content_Types].xml)
    if filename.lower().endswith(".docx"):
        if not content.startswith(b"PK\x03\x04"):
            return False, "File header does not match a valid DOCX (OpenXML) document."
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as z:
                names = z.namelist()
                if not any("word/" in name or "[Content_Types].xml" in name for name in names):
                    return False, "Archive does not contain Word document structure."
        except zipfile.BadZipFile:
            return False, "Corrupted DOCX archive."
        return True, "Valid DOCX"

    return False, f"Unsupported file type for {filename}"
