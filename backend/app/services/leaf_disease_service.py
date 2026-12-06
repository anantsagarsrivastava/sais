from __future__ import annotations

from pathlib import Path
from typing import Optional
import uuid
from fastapi import HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import ROOT_DIR, get_settings
from app.db.helpers import get_owned_farm_or_404
from app.dl.disease_classifier import (
    DiseaseModelNotFoundError,
    InvalidLeafImageError,
    get_model_report,
    predict_leaf_disease,
)
from app.dl.disease_kb import DISEASE_KNOWLEDGE_BASE, DIAGNOSTIC_DISCLAIMER
from app.models.predictions import DiseasePrediction
from app.schemas.leaf_disease import (
    DiseaseModelInfoResponse,
    DiseasePredictionResponse,
)


def _resolve_upload_root() -> Path:
    settings = get_settings()
    raw_dir = Path(settings.UPLOAD_DIR)
    if not raw_dir.is_absolute():
        return (ROOT_DIR / raw_dir).resolve()
    return raw_dir.resolve()


def _to_response(record: DiseasePrediction, api_prefix: str) -> DiseasePredictionResponse:
    advisory = record.advisory_snapshot or {}
    return DiseasePredictionResponse(
        id=record.id,
        farm_id=record.farm_id,
        image_url=f"{api_prefix}/leaf-disease/image/{record.id}",
        predicted_label=record.predicted_label,
        display_name=advisory.get("display_name", record.predicted_label),
        confidence=float(record.confidence),
        low_confidence_warning=record.low_confidence_warning,
        top_predictions=record.top_predictions or [],
        advisory=advisory,
        model_version=record.model_version,
        created_at=record.created_at,
    )


def run_leaf_disease_detection(
    db: Session,
    user_id: str,
    file: UploadFile,
    farm_id: Optional[str] = None,
) -> DiseasePredictionResponse:
    settings = get_settings()
    if farm_id:
        get_owned_farm_or_404(db, farm_id, user_id)

    raw_bytes = file.file.read()
    max_bytes = settings.MAX_IMAGE_UPLOAD_MB * 1024 * 1024
    if len(raw_bytes) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Image exceeds maximum upload limit of {settings.MAX_IMAGE_UPLOAD_MB} MB.",
        )

    try:
        result = predict_leaf_disease(raw_bytes)
    except InvalidLeafImageError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    except DiseaseModelNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    upload_dir = _resolve_upload_root() / user_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    safe_filename = f"{uuid.uuid4()}.{result['file_ext']}"
    saved_path = upload_dir / safe_filename
    saved_path.write_bytes(raw_bytes)

    record = DiseasePrediction(
        user_id=user_id,
        farm_id=farm_id,
        image_path=str(saved_path),
        predicted_label=result["predicted_label"],
        confidence=result["confidence"],
        low_confidence_warning=result["low_confidence_warning"],
        top_predictions=result["top_predictions"],
        advisory_snapshot=result["advisory"],
        model_version=result["model_version"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return _to_response(record, settings.API_V1_PREFIX)


def get_owned_scan_image_path(
    db: Session, prediction_id: str, user_id: str
) -> Path:
    record = db.execute(
        select(DiseasePrediction).where(
            DiseasePrediction.id == prediction_id,
            DiseasePrediction.user_id == user_id,
        )
    ).scalar_one_or_none()
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Leaf scan image not found.",
        )
    path = Path(record.image_path)
    if not path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stored image file is no longer available.",
        )
    return path


def get_leaf_model_info() -> DiseaseModelInfoResponse:
    try:
        report = get_model_report()
    except DiseaseModelNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    return DiseaseModelInfoResponse(**report)


def get_knowledge_base() -> dict:
    return {
        "disclaimer": DIAGNOSTIC_DISCLAIMER,
        "entries": [
            {"label": k, **v} for k, v in DISEASE_KNOWLEDGE_BASE.items()
        ],
    }


def get_user_scan_history(
    db: Session, user_id: str
) -> list[DiseasePredictionResponse]:
    settings = get_settings()
    rows = (
        db.execute(
            select(DiseasePrediction)
            .where(DiseasePrediction.user_id == user_id)
            .order_by(DiseasePrediction.created_at.desc())
            .limit(20)
        )
        .scalars()
        .all()
    )
    return [_to_response(r, settings.API_V1_PREFIX) for r in rows]
