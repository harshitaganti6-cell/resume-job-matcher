"""Read resume text from PDF, Word or plain-text files."""
from __future__ import annotations

import io
from pathlib import Path


def read_text(data: bytes, filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        from pypdf import PdfReader

        return "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages)
    if suffix == ".docx":
        import docx

        return "\n".join(p.text for p in docx.Document(io.BytesIO(data)).paragraphs)
    return data.decode("utf-8", errors="ignore")


def read_file(path: str | Path) -> str:
    path = Path(path)
    return read_text(path.read_bytes(), path.name)
