"""
Modal 1.x ASGI deployment definition for SMART AGRICULTURE INTELLIGENCE SYSTEM (SAIS).

Provides 2 GB RAM, CPU PyTorch + ML inference, automatic Alembic migrations against
Neon PostgreSQL, and scale-to-zero execution within Modal's $30/month free Starter credits.

Usage:
    pip install modal
    modal token new
    modal deploy deploy/modal_app.py
"""

from pathlib import Path
import subprocess
import sys

import modal

ROOT_DIR = Path(__file__).resolve().parent.parent

app = modal.App("sais-backend")

image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("libglib2.0-0", "libsm6", "libxext6", "libxrender1", "libgl1")
    .pip_install(
        "torch>=2.5.0",
        "torchvision>=0.20.0",
        index_url="https://download.pytorch.org/whl/cpu",
    )
    .pip_install_from_requirements(str(ROOT_DIR / "backend" / "requirements.txt"))
    .env({"PYTHONPATH": "/app/backend", "UPLOAD_DIR": "/tmp/sais_uploads"})
    .add_local_dir(
        str(ROOT_DIR / "backend"),
        remote_path="/app/backend",
        ignore=[
            ".venv",
            "venv",
            "__pycache__",
            ".pytest_cache",
            "uploads",
            ".dev_auth_users.json",
            "*.pyc",
        ],
    )
    .add_local_dir(
        str(ROOT_DIR / "trained_models"),
        remote_path="/app/trained_models",
        ignore=["__pycache__", "*.pyc"],
    )
)


@app.function(
    image=image,
    secrets=[modal.Secret.from_name("sais-secrets")],
    memory=2048,
    cpu=1.0,
    scaledown_window=300,
)
@modal.asgi_app()
def fastapi_app():
    if "/app/backend" not in sys.path:
        sys.path.insert(0, "/app/backend")

    subprocess.run(
        ["alembic", "-c", "/app/backend/alembic.ini", "upgrade", "head"],
        cwd="/app/backend",
        check=True,
    )

    from app.main import app as sais_fastapi_app

    return sais_fastapi_app
