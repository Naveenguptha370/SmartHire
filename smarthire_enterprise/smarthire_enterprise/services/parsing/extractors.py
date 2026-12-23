"""Multi-format resume text extraction (PDF, DOCX, HTML, Markdown, TXT)."""

from __future__ import annotations

import io
import re
from dataclasses import dataclass, field
from pathlib import Path

import docx
import fitz  # PyMuPDF
from bs4 import BeautifulSoup

from smarthire_enterprise.core.exceptions import ParsingError


@dataclass(frozen=True, slots=True)
class ExtractedDocument:
    """Normalized text extraction result from a resume file."""

    filename: str
    extension: str
    raw_text: str
    page_count: int = 1
    word_count: int = 0
    char_count: int = 0
    warnings: tuple[str, ...] = field(default_factory=tuple)


class ResumeTextExtractor:
    """Extracts and normalizes text from PDF, DOCX, HTML, Markdown, and TXT resumes."""

    SUPPORTED_EXTENSIONS: frozenset[str] = frozenset({".pdf", ".docx", ".txt", ".md", ".html", ".htm"})

    def __init__(self, max_size_bytes: int = 10 * 1024 * 1024) -> None:
        self._max_size_bytes = max_size_bytes

    @staticmethod
    def normalize_text(text: str) -> str:
        """Clean control characters and normalize line endings while preserving paragraph structure."""
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
        lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
        cleaned_lines: list[str] = []
        blank_streak = 0
        for line in lines:
            if not line:
                blank_streak += 1
                if blank_streak <= 1:
                    cleaned_lines.append("")
            else:
                blank_streak = 0
                cleaned_lines.append(line)
        return "\n".join(cleaned_lines).strip()

    def extract_bytes(self, filename: str, content: bytes) -> ExtractedDocument:
        """Extract text from raw file bytes based on file extension."""
        if not content:
            raise ParsingError(f"Resume file '{filename}' is empty")
        if len(content) > self._max_size_bytes:
            raise ParsingError(
                f"Resume file '{filename}' exceeds max size of {self._max_size_bytes} bytes"
            )

        ext = Path(filename).suffix.lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            raise ParsingError(f"Unsupported resume format '{ext}'. Supported: {sorted(self.SUPPORTED_EXTENSIONS)}")

        warnings: list[str] = []
        page_count = 1

        if ext == ".pdf":
            raw_text, page_count = self._extract_pdf(content, warnings)
        elif ext == ".docx":
            raw_text = self._extract_docx(content)
        elif ext in {".html", ".htm"}:
            raw_text = self._extract_html(content)
        else:
            raw_text = self._extract_plain_text(content, warnings)

        normalized = self.normalize_text(raw_text)
        if not normalized:
            warnings.append("Extracted text is empty; document may be image-only.")

        return ExtractedDocument(
            filename=filename,
            extension=ext,
            raw_text=normalized,
            page_count=page_count,
            word_count=len(normalized.split()) if normalized else 0,
            char_count=len(normalized),
            warnings=tuple(warnings),
        )

    def _extract_pdf(self, content: bytes, warnings: list[str]) -> tuple[str, int]:
        try:
            doc = fitz.open(stream=content, filetype="pdf")
        except Exception as exc:
            raise ParsingError(f"Failed to parse PDF document: {exc}") from exc
        pages: list[str] = []
        try:
            page_count = len(doc)
            for page in doc:
                pages.append(page.get_text("text"))
        finally:
            doc.close()
        if page_count > 10:
            warnings.append(f"Resume has {page_count} pages; consider summarizing.")
        return "\n".join(pages), page_count

    def _extract_docx(self, content: bytes) -> str:
        try:
            document = docx.Document(io.BytesIO(content))
        except Exception as exc:
            raise ParsingError(f"Failed to parse DOCX document: {exc}") from exc
        parts: list[str] = [p.text for p in document.paragraphs if p.text.strip()]
        for table in document.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    parts.append(row_text)
        return "\n".join(parts)

    def _extract_html(self, content: bytes) -> str:
        soup = BeautifulSoup(content.decode("utf-8", errors="replace"), "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        return soup.get_text(separator="\n")

    def _extract_plain_text(self, content: bytes, warnings: list[str]) -> str:
        try:
            return content.decode("utf-8")
        except UnicodeDecodeError:
            warnings.append("Decoded using latin-1 fallback.")
            return content.decode("latin-1", errors="replace")
