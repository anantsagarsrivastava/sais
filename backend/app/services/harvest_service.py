from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.helpers import get_latest_farm_weather, get_owned_farm_or_404
from app.ml.harvest_predictor import (
    HarvestModelNotFoundError,
    get_model_report,
    predict_harvest,
)
from app.models.predictions import HarvestPrediction
from app.schemas.harvest import (
    HarvestModelInfoResponse,
    HarvestPredictionResponse,
    HarvestPredictRequest,
)


def run_harvest_prediction(
    db: Session, user_id: str, payload: HarvestPredictRequest
) -> HarvestPredictionResponse:
    crop_type = payload.crop_type
    sowing_date = payload.sowing_date
    avg_temp_c = payload.avg_temp_c
    irrigation = payload.irrigation_availability
    soil_ph = payload.soil_ph

    if payload.farm_id:
        farm = get_owned_farm_or_404(db, payload.farm_id, user_id)
        if not crop_type:
            crop_type = farm.current_crop
        if sowing_date is None:
            sowing_date = farm.sowing_date
        if not irrigation:
            irrigation = farm.irrigation_availability
        if soil_ph is None and farm.soil_info and farm.soil_info.soil_ph is not None:
            soil_ph = float(farm.soil_info.soil_ph)
        if avg_temp_c is None:
            latest_w = get_latest_farm_weather(db, farm.id)
            if latest_w is not None:
                avg_temp_c = float(latest_w.temperature_c)

    if not crop_type or sowing_date is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                "Both crop_type and sowing_date are required. "
                "Update your farm profile or enter them manually."
            ),
        )

    try:
        result = predict_harvest(
            crop_type=crop_type,
            sowing_date=sowing_date,
            country_area=payload.country_area,
            avg_temp_c=avg_temp_c,
            annual_rainfall_mm=payload.annual_rainfall_mm,
            irrigation_availability=irrigation,
            soil_ph=soil_ph,
        )
    except HarvestModelNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    record = HarvestPrediction(
        user_id=user_id,
        farm_id=payload.farm_id,
        crop_name=result["canonical_crop"],
        sowing_date=sowing_date,
        estimated_harvest_date=result["estimated_harvest_date"],
        expected_duration_days=result["expected_duration_days"],
        predicted_yield=result["predicted_yield_kg_per_ha"],
        uncertainty_range=result["uncertainty_range"],
        influencing_factors=result["influencing_factors"],
        model_version=result["model_version"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return HarvestPredictionResponse(
        id=record.id,
        farm_id=record.farm_id,
        crop_name=record.crop_name,
        sowing_date=record.sowing_date,
        estimated_harvest_date=record.estimated_harvest_date,
        expected_duration_days=record.expected_duration_days,
        predicted_yield=(
            float(record.predicted_yield) if record.predicted_yield is not None else None
        ),
        uncertainty_range=record.uncertainty_range,
        influencing_factors=record.influencing_factors,
        yield_note=result["yield_note"],
        model_name=result["model_name"],
        model_version=record.model_version,
        created_at=record.created_at,
    )


def get_harvest_model_info() -> HarvestModelInfoResponse:
    try:
        report = get_model_report()
    except HarvestModelNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    return HarvestModelInfoResponse(**report)


def get_user_harvest_history(db: Session, user_id: str) -> list[HarvestPredictionResponse]:
    rows = (
        db.execute(
            select(HarvestPrediction)
            .where(HarvestPrediction.user_id == user_id)
            .order_by(HarvestPrediction.created_at.desc())
            .limit(25)
        )
        .scalars()
        .all()
    )
    return [
        HarvestPredictionResponse(
            id=r.id,
            farm_id=r.farm_id,
            crop_name=r.crop_name,
            sowing_date=r.sowing_date,
            estimated_harvest_date=r.estimated_harvest_date,
            expected_duration_days=r.expected_duration_days,
            predicted_yield=(
                float(r.predicted_yield) if r.predicted_yield is not None else None
            ),
            uncertainty_range=r.uncertainty_range,
            influencing_factors=r.influencing_factors or [],
            yield_note=f"Model {r.model_version}",
            model_name=r.model_version,
            model_version=r.model_version,
            created_at=r.created_at,
        )
        for r in rows
    ]
