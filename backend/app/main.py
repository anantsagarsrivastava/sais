from contextlib import asynccontextmanager
import inspect
import logging
import threading
from typing import Any
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_router
from app.core.config import ROOT_DIR, get_settings
from app.db.session import check_database_connection
from app.services.market_service import background_sync_agmarknet_if_configured

settings = get_settings()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    if (
        settings.APP_ENV.lower() == "production"
        and settings.JWT_SECRET_KEY.startswith("dev-insecure")
    ):
        logger.warning(
            "SAIS started in production mode with a default JWT_SECRET_KEY. "
            "Set a strong random JWT_SECRET_KEY in environment secrets."
        )
    threading.Thread(
        target=background_sync_agmarknet_if_configured,
        daemon=True,
    ).start()
    yield


_app_kwargs: dict = {
    "title": settings.APP_NAME,
    "version": "1.0.0",
    "docs_url": "/docs",
    "redoc_url": "/redoc",
    "lifespan": lifespan,
}

# FastAPI 0.165+ enables native OpenTelemetry middleware that can fail with
# opentelemetry-api 1.46+ (_logs.get_logger signature mismatch); disable it unless configured.
if "telemetry" in inspect.signature(FastAPI.__init__).parameters:
    _app_kwargs["telemetry"] = {
        "tracing": False,
        "metrics": False,
        "logs": False,
        "operation_spans": False,
    }

app = FastAPI(**_app_kwargs)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["System"])
def service_root() -> dict[str, str]:
    """Root endpoint returning basic service metadata and navigation links."""
    return {
        "service": settings.APP_NAME,
        "status": "ok",
        "health": f"{settings.API_V1_PREFIX}/health",
        "docs": "/docs",
    }


@app.get(f"{settings.API_V1_PREFIX}/health", tags=["System"])
def health_check() -> dict[str, Any]:
    """System health check verifying API, PostgreSQL database, and ML/DL model artifacts."""
    db_connected = check_database_connection()
    models_root = ROOT_DIR / "trained_models"
    return {
        "status": "ok" if db_connected else "degraded",
        "service": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "database": "postgresql_connected" if db_connected else "postgresql_unreachable",
        "models": {
            "crop_recommendation": (
                models_root / "crop_recommendation" / "best_model.joblib"
            ).exists(),
            "harvest_prediction": (
                models_root / "harvest_prediction" / "best_model.joblib"
            ).exists(),
            "leaf_disease": (
                models_root / "leaf_disease" / "leaf_disease_mobilenetv3.pt"
            ).exists(),
        },
        "agmarknet_configured": bool(settings.DATA_GOV_IN_API_KEY.strip()),
    }


app.include_router(api_router, prefix=settings.API_V1_PREFIX)
