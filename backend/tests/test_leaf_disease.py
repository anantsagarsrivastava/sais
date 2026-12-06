import io
from pathlib import Path
from PIL import Image
import pytest
from fastapi import HTTPException, UploadFile
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.api.v1 import leaf_disease as leaf_router
from app.auth.store import SqlAlchemyUserRepository, UserRecord
from app.db.base import Base
import app.models  # noqa: F401
from app.schemas.auth import RegisterRequest
from app.services import auth_service


@pytest.fixture
def db() -> Session:
    engine = create_engine("sqlite:///:memory:", future=True)

    @event.listens_for(engine, "connect")
    def enable_fk(dbapi_conn, _conn_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def _create_user(db: Session, email: str) -> UserRecord:
    repo = SqlAlchemyUserRepository(db)
    res = auth_service.register_user(
        RegisterRequest(
            full_name="Vision Tester",
            email=email,
            password="Password123",
            confirm_password="Password123",
            phone_number="+91 9876543210",
            location="Lucknow, UP",
        ),
        repo=repo,
    )
    user = repo.get_by_id(res.user.id)
    assert user is not None
    return user


def _make_sample_png_bytes() -> bytes:
    img = Image.new("RGB", (256, 256), color=(34, 139, 34))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_leaf_model_info_kb_and_invalid_image_rejected(db: Session):
    farmer = _create_user(db, "leaf_tester@example.com")

    info = leaf_router.leaf_model_info(_current_user=farmer)
    assert info.dataset["num_classes"] == 10
    assert info.metrics["val_accuracy"] > 0.5

    kb = leaf_router.knowledge_base_endpoint(_current_user=farmer)
    assert len(kb["entries"]) == 10

    bad_upload = UploadFile(filename="bad.txt", file=io.BytesIO(b"not an image"))
    with pytest.raises(HTTPException) as exc:
        leaf_router.predict_leaf_disease_endpoint(
            file=bad_upload, farm_id=None, current_user=farmer, db=db
        )
    assert exc.value.status_code == 422


def test_leaf_prediction_persistence_and_image_ownership(db: Session, tmp_path: Path, monkeypatch):
    from app.core.config import get_settings

    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    get_settings.cache_clear()

    owner = _create_user(db, "leaf_owner@example.com")
    intruder = _create_user(db, "leaf_intruder@example.com")

    sample_bytes = _make_sample_png_bytes()
    upload = UploadFile(filename="leaf.png", file=io.BytesIO(sample_bytes))
    res = leaf_router.predict_leaf_disease_endpoint(
        file=upload, farm_id=None, current_user=owner, db=db
    )
    assert res.predicted_label
    assert 0.0 <= res.confidence <= 1.0
    assert "symptoms" in res.advisory
    assert "disclaimer" in res.advisory

    # Owner can access uploaded image; intruder receives 404
    img_resp = leaf_router.get_scan_image(res.id, current_user=owner, db=db)
    assert Path(img_resp.path).exists()

    with pytest.raises(HTTPException) as exc:
        leaf_router.get_scan_image(res.id, current_user=intruder, db=db)
    assert exc.value.status_code == 404
    get_settings.cache_clear()
