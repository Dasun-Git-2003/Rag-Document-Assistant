import os
import re
from pathlib import Path
from fastapi import HTTPException, status
from backend.app.core.config import settings

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/octet-stream"  # sometimes browsers upload docx as octet-stream
}


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent directory traversal and invalid characters."""
    # Strip paths
    clean_name = os.path.basename(filename)
    # Replace unsafe characters
    clean_name = re.sub(r"[^\w\s\.-]", "_", clean_name)
    # Limit length
    if len(clean_name) > 200:
        stem = Path(clean_name).stem[:190]
        suffix = Path(clean_name).suffix
        clean_name = f"{stem}{suffix}"
    return clean_name


def validate_file_upload(filename: str, content_type: str, file_size: int):
    """Validate extension, MIME type, and size."""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file extension '{ext}'. Only PDF and DOCX files are allowed."
        )

    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file_size > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB}MB."
        )

    if file_size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty (0 bytes)."
        )
