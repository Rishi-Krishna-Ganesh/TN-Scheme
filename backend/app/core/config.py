"""Application settings supporting PostgreSQL (primary) and local Windows SQLite fallback."""
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    PROJECT_NAME: str = "AI-Based Tamil Nadu Rural Government Scheme Recommender System"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"

    # Primary DB target is PostgreSQL (e.g. postgresql+psycopg://tn_admin:pass@localhost:5432/tn_schemes_db)
    # Defaults locally on Windows to zero-config SQLite file if DATABASE_URL is not set in environment.
    DATABASE_URL: str = f"sqlite:///{(BASE_DIR / 'tn_schemes.db').as_posix()}"

    JWT_SECRET_KEY: str = "tn-rural-scheme-recommender-jwt-secret-key-2026-secure"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 720

    # 32-byte url-safe base64 Fernet key for optional PII encryption at rest
    PII_ENCRYPTION_KEY: str = "MDEyMzQ1Njc4OWFiY2RlZjAxMjM0NTY3ODlhYmNkZWY="

    ENABLE_BACKGROUND_SCHEDULER: bool = True
    MONITOR_INTERVAL_MINUTES: int = 360
    DATA_GOV_IN_API_KEY: str = ""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
