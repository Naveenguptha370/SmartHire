"""Shared pytest fixtures for SmartHire Enterprise test suite."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Ensure smarthire_enterprise package is importable without editable install
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from smarthire_enterprise.core.config import Settings  # noqa: E402


@pytest.fixture
def test_settings() -> Settings:
    """Return isolated test configuration."""
    return Settings(
        environment="testing",
        database_url="sqlite:///:memory:",
        debug=True,
        mask_pii_in_logs=True,
    )
