"""Unit tests for ResumeTextExtractor across TXT, HTML, PDF, and DOCX."""

from __future__ import annotations

import io

import docx
import fitz
import pytest

from smarthire_enterprise.core.exceptions import ParsingError
from smarthire_enterprise.services.parsing.extractors import ResumeTextExtractor


def test_extract_txt_and_html() -> None:
    extractor = ResumeTextExtractor()
    txt_doc = extractor.extract_bytes("resume.txt", b"Alex Mercer\n\nSenior Python Engineer\t\tFastAPI")
    assert txt_doc.word_count == 6
    assert "Senior Python Engineer FastAPI" in txt_doc.raw_text

    html_doc = extractor.extract_bytes(
        "resume.html",
        b"<html><style>.x{}</style><body><h1>Priya Nair</h1><p>ML Engineer</p></body></html>",
    )
    assert "Priya Nair" in html_doc.raw_text
    assert ".x{}" not in html_doc.raw_text


def test_extract_pdf_and_docx() -> None:
    extractor = ResumeTextExtractor()

    # Create in-memory PDF
    pdf_doc = fitz.open()
    page = pdf_doc.new_page()
    page.insert_text((72, 72), "Marcus Vance - DevOps & Kubernetes Architect")
    pdf_bytes = pdf_doc.tobytes()
    pdf_doc.close()

    extracted_pdf = extractor.extract_bytes("marcus.pdf", pdf_bytes)
    assert extracted_pdf.page_count == 1
    assert "Kubernetes Architect" in extracted_pdf.raw_text

    # Create in-memory DOCX
    d = docx.Document()
    d.add_paragraph("Elena Rostova")
    d.add_paragraph("Staff Data Scientist - PyTorch & SQL")
    buf = io.BytesIO()
    d.save(buf)

    extracted_docx = extractor.extract_bytes("elena.docx", buf.getvalue())
    assert "Elena Rostova" in extracted_docx.raw_text
    assert "PyTorch" in extracted_docx.raw_text


def test_extractor_validation_errors() -> None:
    extractor = ResumeTextExtractor(max_size_bytes=50)
    with pytest.raises(ParsingError, match="empty"):
        extractor.extract_bytes("empty.txt", b"")
    with pytest.raises(ParsingError, match="exceeds max size"):
        extractor.extract_bytes("big.txt", b"x" * 100)
    with pytest.raises(ParsingError, match="Unsupported resume format"):
        extractor.extract_bytes("image.png", b"123")
