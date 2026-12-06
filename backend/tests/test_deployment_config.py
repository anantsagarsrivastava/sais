from app.core.config import Settings
from app.main import service_root


def test_database_url_scheme_normalization_for_cloud_postgres() -> None:
    s1 = Settings(DATABASE_URL="postgres://user:pass@ep-cool-host.neon.tech/neondb?sslmode=require")
    assert s1.DATABASE_URL.startswith("postgresql+psycopg://")

    s2 = Settings(DATABASE_URL="postgresql://user:pass@host:5432/sais_db")
    assert s2.DATABASE_URL == "postgresql+psycopg://user:pass@host:5432/sais_db"

    s3 = Settings(DATABASE_URL="postgresql+psycopg://user:pass@host:5432/sais_db")
    assert s3.DATABASE_URL == "postgresql+psycopg://user:pass@host:5432/sais_db"


def test_cors_origins_parsing_and_frontend_url_merge(monkeypatch) -> None:
    monkeypatch.setenv("BACKEND_CORS_ORIGINS", "https://custom-domain.com/,http://localhost:5173")
    monkeypatch.setenv("FRONTEND_URL", "https://sais-app.vercel.app/")
    settings = Settings()
    assert "https://custom-domain.com" in settings.BACKEND_CORS_ORIGINS
    assert "http://localhost:5173" in settings.BACKEND_CORS_ORIGINS
    assert "https://sais-app.vercel.app" in settings.BACKEND_CORS_ORIGINS


def test_root_service_endpoint_metadata() -> None:
    payload = service_root()
    assert payload["status"] == "ok"
    assert payload["health"] == "/api/v1/health"
    assert payload["docs"] == "/docs"
