from functools import lru_cache
from pathlib import Path
from typing import Annotated, List
from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "SMART AGRICULTURE INTELLIGENCE SYSTEM (SAIS)"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    FRONTEND_URL: str = "http://localhost:5173"
    BACKEND_CORS_ORIGINS: Annotated[List[str], NoDecode] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    # Database (PostgreSQL)
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = ""
    POSTGRES_DB: str = "sais_db"
    DATABASE_URL: str = "postgresql+psycopg://postgres@localhost:5432/sais_db"

    # Security & JWT
    JWT_SECRET_KEY: str = "dev-insecure-change-in-env-before-production-use-only"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Optional SMTP for Password Reset Emails
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = "noreply@sais-agri.local"
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 30

    # External APIs
    OPEN_METEO_BASE_URL: str = "https://api.open-meteo.com/v1"
    OPEN_METEO_GEOCODING_URL: str = "https://geocoding-api.open-meteo.com/v1"
    DATA_GOV_IN_API_KEY: str = ""
    DATA_GOV_IN_AGMARKNET_RESOURCE_ID: str = "9ef84268-d588-465a-a308-a864a43d0070"

    # ML / DL & Uploads
    MODEL_REGISTRY_DIR: str = "./trained_models"
    UPLOAD_DIR: str = "./backend/uploads"
    MAX_IMAGE_UPLOAD_MB: int = 10

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if isinstance(value, str):
            trimmed = value.strip()
            if trimmed.startswith("postgres://"):
                return "postgresql+psycopg://" + trimmed[len("postgres://") :]
            if trimmed.startswith("postgresql://"):
                return "postgresql+psycopg://" + trimmed[len("postgresql://") :]
            return trimmed
        return value

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | List[str]) -> List[str]:
        if isinstance(value, str):
            stripped = value.strip()
            if stripped.startswith("["):
                import json

                return [str(origin).strip().rstrip("/") for origin in json.loads(stripped) if str(origin).strip()]
            return [origin.strip().rstrip("/") for origin in stripped.split(",") if origin.strip()]
        return [str(origin).strip().rstrip("/") for origin in value if str(origin).strip()]

    @model_validator(mode="after")
    def merge_frontend_url_into_cors(self) -> "Settings":
        frontend_origin = self.FRONTEND_URL.strip().rstrip("/")
        if frontend_origin and frontend_origin not in self.BACKEND_CORS_ORIGINS:
            self.BACKEND_CORS_ORIGINS.append(frontend_origin)
        return self


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
