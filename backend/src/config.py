"""Application configuration."""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """App settings from environment."""

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/security_dashboard"
    jwt_secret: str = "change-me-in-production-use-long-random-string"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    mfa_encryption_key: str | None = None  # Base64 32-byte key for Fernet
    totp_issuer: str = "Security Dashboard"

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
