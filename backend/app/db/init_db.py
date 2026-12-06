"""Create the configured PostgreSQL database if it does not already exist."""

import psycopg
from psycopg import sql

from app.core.config import get_settings


def ensure_database_exists() -> str:
    settings = get_settings()
    admin_dsn = (
        f"postgresql://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}"
        f"@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/postgres"
    )
    with psycopg.connect(admin_dsn, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (settings.POSTGRES_DB,),
            )
            exists = cur.fetchone() is not None
            if not exists:
                cur.execute(
                    sql.SQL("CREATE DATABASE {}").format(
                        sql.Identifier(settings.POSTGRES_DB)
                    )
                )
                return f"created:{settings.POSTGRES_DB}"
            return f"exists:{settings.POSTGRES_DB}"


if __name__ == "__main__":
    print(ensure_database_exists())
