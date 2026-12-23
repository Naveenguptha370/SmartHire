"""XSS/HTML sanitization, path traversal guards, URL validation, and magic-byte file checks."""

from __future__ import annotations

import html
import re
from pathlib import Path

from smarthire_enterprise.core.exceptions import ValidationError


class InputSanitizer:
    """Sanitizes untrusted user inputs, filenames, URLs, and uploaded file headers."""

    SCRIPT_TAG_RE = re.compile(r"<\s*script[^>]*>.*?<\s*/\s*script\s*>", re.IGNORECASE | re.DOTALL)
    HTML_TAG_RE = re.compile(r"<[^>]+>")
    SAFE_FILENAME_RE = re.compile(r"[^A-Za-z0-9._-]")

    MAGIC_SIGNATURES: dict[str, tuple[bytes, ...]] = {
        ".pdf": (b"%PDF-",),
        ".docx": (b"PK\x03\x04", b"PK\x05\x06"),
    }

    @classmethod
    def strip_html(cls, text: str) -> str:
        """Remove script blocks and HTML tags, then unescape/clean whitespace."""
        no_scripts = cls.SCRIPT_TAG_RE.sub("", text)
        no_tags = cls.HTML_TAG_RE.sub("", no_scripts)
        return re.sub(r"\s+", " ", html.unescape(no_tags)).strip()

    @classmethod
    def escape_html(cls, text: str) -> str:
        """Escape HTML special characters for safe rendering."""
        return html.escape(text, quote=True)

    @classmethod
    def sanitize_filename(cls, filename: str) -> str:
        """Prevent path traversal and strip unsafe characters from uploaded filenames."""
        base = Path(filename).name
        cleaned = cls.SAFE_FILENAME_RE.sub("_", base).strip("._")
        if not cleaned:
            raise ValidationError("Invalid or empty filename after sanitization")
        return cleaned[:180]

    @staticmethod
    def validate_http_url(url: str) -> str:
        """Ensure URLs use only http:// or https:// schemes (blocks javascript:/data:)."""
        trimmed = url.strip()
        if not trimmed:
            return ""
        low = trimmed.lower()
        if not (low.startswith("https://") or low.startswith("http://")):
            raise ValidationError("URL must begin with http:// or https://")
        return trimmed

    @classmethod
    def validate_file_magic_bytes(cls, filename: str, content: bytes) -> None:
        """Verify file header magic bytes match the declared extension."""
        ext = Path(filename).suffix.lower()
        if ext in cls.MAGIC_SIGNATURES:
            sigs = cls.MAGIC_SIGNATURES[ext]
            if not any(content.startswith(sig) for sig in sigs):
                raise ValidationError(
                    f"File '{filename}' content does not match expected {ext} signature"
                )
        elif ext in {".txt", ".md", ".html", ".htm"}:
            if b"\x00" in content[:4096]:
                raise ValidationError(f"Binary null bytes detected in text file '{filename}'")
