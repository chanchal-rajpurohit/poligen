"""Extract plain text from PDF / DOCX / TXT bytes."""
import io

import PyPDF2
import docx
from fastapi import HTTPException


def extract_text(raw: bytes, filename: str) -> str:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if ext == "pdf":
        reader = PyPDF2.PdfReader(io.BytesIO(raw))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    elif ext in ("docx", "doc"):
        doc = docx.Document(io.BytesIO(raw))
        text = "\n".join(p.text for p in doc.paragraphs)
    elif ext == "txt":
        text = raw.decode("utf-8", errors="replace")
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '.{ext}'. Upload PDF, DOCX, or TXT.",
        )

    text = text.strip()
    if not text:
        raise HTTPException(
            status_code=422,
            detail="No readable text found. The file may be a scanned/image PDF.",
        )
    return text
