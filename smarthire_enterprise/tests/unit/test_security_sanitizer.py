"""Unit tests for InputSanitizer."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import ValidationError
from smarthire_enterprise.services.security.sanitizer import InputSanitizer


def test_sanitizer_xss_filename_url_and_magic_bytes() -> None:
    cleaned = InputSanitizer.strip_html("<script>alert(1)</script><b>Senior</b> Engineer")
    assert cleaned == "Senior Engineer"

    safe_name = InputSanitizer.sanitize_filename("../../etc/passwd;rm -rf.pdf")
    assert "/" not in safe_name and ".." not in safe_name
    assert safe_name.endswith(".pdf")

    assert InputSanitizer.validate_http_url("https://github.com/alex") == "https://github.com/alex"
    with pytest.raises(ValidationError):
        InputSanitizer.validate_http_url("javascript:alert(1)")

    InputSanitizer.validate_file_magic_bytes("cv.pdf", b"%PDF-1.7\n...")
    with pytest.raises(ValidationError, match="signature"):
        InputSanitizer.validate_file_magic_bytes("fake.pdf", b"MZ\x90\x00exe")
