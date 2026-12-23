"""Enterprise configuration management with environment overrides and validation."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="SMARTHIRE_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "SmartHire Enterprise"
    app_version: str = "2.0.0"
    environment: Literal["development", "testing", "staging", "production"] = "development"
    debug: bool = False

    # Database
    database_url: str = "sqlite:///./smarthire_enterprise.db"
    db_echo: bool = False
    db_pool_size: int = Field(default=10, ge=1, le=100)

    # Security & Auth
    jwt_secret_key: str = Field(default="dev-only-change-in-production-secret-key-32bytes", min_length=16)
    jwt_algorithm: str = "HS256"
    access_token_ttl_minutes: int = Field(default=30, ge=1, le=1440)
    refresh_token_ttl_days: int = Field(default=7, ge=1, le=90)
    password_min_length: int = Field(default=8, ge=6, le=128)
    bcrypt_rounds: int = Field(default=10, ge=4, le=16)

    # Rate limiting & Pagination
    default_page_size: int = Field(default=20, ge=1, le=100)
    max_page_size: int = Field(default=100, ge=10, le=500)
    rate_limit_requests_per_minute: int = Field(default=120, ge=1)

    # Resume Parsing & Matching
    max_resume_size_bytes: int = Field(default=10 * 1024 * 1024, ge=1024)
    allowed_resume_extensions: tuple[str, ...] = (".pdf", ".docx", ".txt", ".md", ".html")
    matching_engine_mode: Literal["local", "hybrid"] = "local"

    # Caching
    cache_ttl_seconds: int = Field(default=300, ge=0)
    cache_max_entries: int = Field(default=2048, ge=16)

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_format: Literal["console", "json"] = "console"
    mask_pii_in_logs: bool = True

    @field_validator("jwt_secret_key")
    @classmethod
    def validate_secret_in_prod(cls, value: str, info) -> str:
        """Ensure production deployments never use the default development secret."""
        env = info.data.get("environment", "development")
        if env == "production" and "dev-only" in value:
            raise ValueError("Production environment requires a secure SMARTHIRE_JWT_SECRET_KEY")
        return value

    @property
    def is_production(self) -> bool:
        """Return True when running in production mode."""
        return self.environment == "production"

    @property
    def is_testing(self) -> bool:
        """Return True when running in test mode."""
        return self.environment == "testing"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
