import re
import hashlib
from typing import List

def clean_text(text: str) -> str:
    """Clean text by standardizing whitespace, removing control characters, and trimming."""
    if not text:
        return ""
    # Replace non-breaking spaces and carriage returns
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\xa0", " ")
    # Replace multiple spaces/tabs with single space, keeping linebreaks
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    # Remove consecutive empty lines (leave at most 2)
    cleaned = []
    empty_count = 0
    for line in lines:
        if not line:
            empty_count += 1
            if empty_count <= 1:
                cleaned.append("")
        else:
            empty_count = 0
            cleaned.append(line)
    return "\n".join(cleaned).strip()

def compute_hash(content: bytes) -> str:
    """Compute SHA-256 hash of binary content."""
    return hashlib.sha256(content).hexdigest()

def truncate_text(text: str, max_chars: int = 200) -> str:
    """Truncate text to max_chars with ellipsis."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "..."
