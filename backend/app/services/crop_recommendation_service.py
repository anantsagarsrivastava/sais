from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.helpers import get_latest_farm_weather, get_owned_farm_or_404
from app.ml.crop_recommender import (
    CropModelNotFoundError,
    get_model_report,
    predict_crop,
)
from app.models.predictions import CropRecommendation
from app.schemas.crop_recommendation import (
    CropModelInfoResponse,
    CropPredictionRequest,
    CropPredictionResponse,
)


def _resolve_features(
    db: Session, user_id: str, payload: CropPredictionRequest
) -> dict[str, float]:
    resolved = {
        "N": payload.nitrogen,
        "P": payload.phosphorus,
        "K": payload.potassium,
        "temperature": payload.temperature,
        "humidity": payload.humidity,
        "ph": payload.soil_ph,
        "rainfall": payload.rainfall,
    }

    if payload.farm_id:
        farm = get_owned_farm_or_404(db, payload.farm_id, user_id)
        soil = farm.soil_info
        if soil is not None:
            if resolved["N"] is None and soil.nitrogen is not None:
                resolved["N"] = float(soil.nitrogen)
            if resolved["P"] is None and soil.phosphorus is not None:
                resolved["P"] = float(soil.phosphorus)
            if resolved["K"] is None and soil.potassium is not None:
                resolved["K"] = float(soil.potassium)
            if resolved["ph"] is None and soil.soil_ph is not None:
                resolved["ph"] = float(soil.soil_ph)

        weather = get_latest_farm_weather(db, farm.id)
        if weather is not None:
            if resolved["temperature"] is None:
                resolved["temperature"] = float(weather.temperature_c)
            if resolved["humidity"] is None:
                resolved["humidity"] = float(weather.humidity_pct)
            if resolved["rainfall"] is None:
                # Use seasonal/monthly estimate if daily rain is 0? No: pass actual recorded value transparently.
                resolved["rainfall"] = float(weather.rainfall_mm)

    missing = [k for k, v in resolved.items() if v is None]
    if missing:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"Missing required inputs: {', '.join(missing)}. "
                "Update your farm's soil/weather records or enter the values manually."
            ),
        )

    return {k: float(v) for k, v in resolved.items() if v is not None}


def run_crop_recommendation(
    db: Session, user_id: str, payload: CropPredictionRequest
) -> CropPredictionResponse:
    features = _resolve_features(db, user_id, payload)

    try:
        result = predict_crop(features)
    except CropModelNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    record = CropRecommendation(
        user_id=user_id,
        farm_id=payload.farm_id,
        input_features=features,
        recommended_crop=result["recommended_crop"],
        confidence=result["confidence"],
        alternatives=result["alternatives"],
        shap_explanation=result["shap_explanation"],
        model_version=result["model_version"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return CropPredictionResponse(
        id=record.id,
        farm_id=record.farm_id,
        input_features=features,
        recommended_crop=record.recommended_crop,
        confidence=float(record.confidence),
        alternatives=result["alternatives"],
        shap_explanation=result["shap_explanation"],
        model_name=result["model_name"],
        model_version=record.model_version,
        out_of_range_warnings=result["out_of_range_warnings"],
        created_at=record.created_at,
    )


def get_crop_model_info() -> CropModelInfoResponse:
    try:
        report = get_model_report()
    except CropModelNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    return CropModelInfoResponse(**report)


def get_user_crop_history(db: Session, user_id: str) -> list[CropPredictionResponse]:
    rows = (
        db.execute(
            select(CropRecommendation)
            .where(CropRecommendation.user_id == user_id)
            .order_by(CropRecommendation.created_at.desc())
            .limit(25)
        )
        .scalars()
        .all()
    )
    results = []
    for r in rows:
        results.append(
            CropPredictionResponse(
                id=r.id,
                farm_id=r.farm_id,
                input_features=r.input_features,
                recommended_crop=r.recommended_crop,
                confidence=float(r.confidence),
                alternatives=r.alternatives or [],
                shap_explanation=r.shap_explanation or [],
                model_name=r.model_version,
                model_version=r.model_version,
                out_of_range_warnings=[],
                created_at=r.created_at,
            )
        )
    return results
