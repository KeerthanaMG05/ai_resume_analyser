"""Resume parsing service leveraging file processing and NLP."""

from __future__ import annotations

import io
import re
from typing import Any, Dict, List

import docx  # type: ignore
from PyPDF2 import PdfReader

TECH_KEYWORDS = {
    "python",
    "java",
    "javascript",
    "sql",
    "aws",
    "azure",
    "docker",
    "kubernetes",
    "tensorflow",
    "pytorch",
    "machine learning",
    "data science",
}

EMAIL_PATTERN = re.compile(r"[\w\.]+@[\w\.-]+", re.IGNORECASE)
PHONE_PATTERN = re.compile(r"\+?\d[\d\s\-\(\)]{7,}\d")


def _extract_pdf_text(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    pages: List[str] = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)
    return "\n".join(pages)


def _extract_docx_text(file_bytes: bytes) -> str:
    document = docx.Document(io.BytesIO(file_bytes))
    return "\n".join(para.text for para in document.paragraphs)


def _basic_skill_extraction(text: str) -> List[str]:
    lowered = text.lower()
    return sorted({skill for skill in TECH_KEYWORDS if skill in lowered})


def parse_resume(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    """Extract raw text and basic attributes from a resume file."""

    extension = filename.lower().split(".")[-1]
    if extension == "pdf":
        raw_text = _extract_pdf_text(file_bytes)
    elif extension in {"doc", "docx"}:
        raw_text = _extract_docx_text(file_bytes)
    else:
        raw_text = file_bytes.decode("utf-8", errors="ignore")

    email_match = EMAIL_PATTERN.search(raw_text)
    phone_match = PHONE_PATTERN.search(raw_text)

    skills = _basic_skill_extraction(raw_text)

    return {
        "name": None,
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0) if phone_match else None,
        "skills": skills,
        "experience": [],
        "education": [],
        "text": raw_text,
        "filename": filename,
    }

