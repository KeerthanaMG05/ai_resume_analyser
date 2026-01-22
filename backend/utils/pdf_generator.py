"""Placeholder PDF generator."""

from typing import Dict


def generate_pdf_from_text(report_payload: Dict[str, str]) -> bytes:
    lines = [f"{key}: {value}" for key, value in report_payload.items()]
    return "\n".join(lines).encode("utf-8")


