from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.store import UserRecord
from app.db.helpers import get_latest_farm_weather, list_user_farms
from app.models.farm import CropHistory, WeatherHistory
from app.models.predictions import (
    CropRecommendation,
    DiseasePrediction,
    HarvestPrediction,
    MarketPrice,
    RiskPrediction,
)
from app.schemas.dashboard import (
    DashboardSummaryResponse,
    InsightItem,
    PredictionHistoryItem,
)
from app.services.insights_service import synthesize_ai_insights


def get_dashboard_summary(db: Session, user: UserRecord) -> DashboardSummaryResponse:
    """
    Build dashboard KPIs and chart series strictly from real database records.
    Returns empty arrays / None when data is not yet available (never fabricates metrics).
    """
    farms = list_user_farms(db, user.id)
    total_area = round(sum(float(f.farm_area_hectares) for f in farms), 2)
    primary_farm = farms[0] if farms else None

    current_crop = next((f.current_crop for f in farms if f.current_crop), None)
    primary_location = (
        f"{primary_farm.location} ({primary_farm.district}, {primary_farm.state})"
        if primary_farm
        else user.location
    )

    current_weather = None
    weather_trends: list[dict] = []
    if primary_farm is not None:
        latest_w = get_latest_farm_weather(db, primary_farm.id)
        if latest_w is not None:
            current_weather = {
                "temperature_c": float(latest_w.temperature_c),
                "humidity_pct": float(latest_w.humidity_pct),
                "rainfall_mm": float(latest_w.rainfall_mm),
                "wind_speed_kmh": float(latest_w.wind_speed_kmh),
                "recorded_at": latest_w.recorded_at.isoformat(),
                "source": latest_w.source,
            }
            daily = (latest_w.raw_payload or {}).get("daily")
            if daily and daily.get("time"):
                dates = daily.get("time", [])
                t_max = daily.get("temperature_2m_max", [])
                t_min = daily.get("temperature_2m_min", [])
                rain = daily.get("precipitation_sum", [])
                for i, d_str in enumerate(dates):
                    weather_trends.append(
                        {
                            "date": d_str,
                            "temp_max_c": t_max[i] if i < len(t_max) else None,
                            "temp_min_c": t_min[i] if i < len(t_min) else None,
                            "rainfall_mm": rain[i] if i < len(rain) else 0,
                        }
                    )
            else:
                hist_rows = (
                    db.execute(
                        select(WeatherHistory)
                        .where(WeatherHistory.farm_id == primary_farm.id)
                        .order_by(WeatherHistory.recorded_at.asc())
                        .limit(14)
                    )
                    .scalars()
                    .all()
                )
                for row in hist_rows:
                    weather_trends.append(
                        {
                            "date": row.recorded_at.strftime("%Y-%m-%d"),
                            "temp_max_c": float(row.temperature_c),
                            "temp_min_c": float(row.temperature_c),
                            "rainfall_mm": float(row.rainfall_mm),
                        }
                    )

    latest_risk = db.execute(
        select(RiskPrediction)
        .where(RiskPrediction.user_id == user.id)
        .order_by(RiskPrediction.created_at.desc())
        .limit(1)
    ).scalar_one_or_none()

    latest_harvest = db.execute(
        select(HarvestPrediction)
        .where(HarvestPrediction.user_id == user.id)
        .order_by(HarvestPrediction.created_at.desc())
        .limit(1)
    ).scalar_one_or_none()

    farm_ids = [f.id for f in farms]
    crop_performance: list[dict] = []
    if farm_ids:
        ch_rows = (
            db.execute(
                select(CropHistory)
                .where(
                    CropHistory.farm_id.in_(farm_ids),
                    CropHistory.actual_yield_kg_per_ha.is_not(None),
                )
                .order_by(CropHistory.created_at.asc())
                .limit(12)
            )
            .scalars()
            .all()
        )
        for ch in ch_rows:
            crop_performance.append(
                {
                    "label": f"{ch.crop_name} ({ch.season or 'Season'})",
                    "yield_kg_per_ha": float(ch.actual_yield_kg_per_ha or 0),
                }
            )

    # Market price trends: prefer user's current crop if present, otherwise top stored crop
    market_price_trends: list[dict] = []
    mp_rows: list[MarketPrice] = []
    if current_crop:
        mp_rows = list(
            db.execute(
                select(MarketPrice)
                .where(MarketPrice.crop_name.ilike(f"%{current_crop.strip()}%"))
                .order_by(MarketPrice.price_date.asc())
                .limit(14)
            )
            .scalars()
            .all()
        )
    if not mp_rows:
        top_crop = db.execute(
            select(MarketPrice.crop_name).limit(1)
        ).scalar_one_or_none()
        if top_crop:
            mp_rows = list(
                db.execute(
                    select(MarketPrice)
                    .where(MarketPrice.crop_name == top_crop)
                    .order_by(MarketPrice.price_date.asc())
                    .limit(14)
                )
                .scalars()
                .all()
            )

    for mp in mp_rows:
        market_price_trends.append(
            {
                "date": mp.market_name or mp.price_date.isoformat(),
                "crop": mp.crop_name,
                "modal_price": float(mp.modal_price),
                "min_price": float(mp.min_price) if mp.min_price is not None else None,
                "max_price": float(mp.max_price) if mp.max_price is not None else None,
            }
        )

    crop_count = len(
        db.execute(select(CropRecommendation.id).where(CropRecommendation.user_id == user.id))
        .scalars()
        .all()
    )
    risk_count = len(
        db.execute(select(RiskPrediction.id).where(RiskPrediction.user_id == user.id))
        .scalars()
        .all()
    )
    harvest_count = len(
        db.execute(select(HarvestPrediction.id).where(HarvestPrediction.user_id == user.id))
        .scalars()
        .all()
    )
    disease_count = len(
        db.execute(select(DiseasePrediction.id).where(DiseasePrediction.user_id == user.id))
        .scalars()
        .all()
    )

    historical_predictions = [
        {"module": "Crop Rec", "count": crop_count},
        {"module": "Risk", "count": risk_count},
        {"module": "Harvest", "count": harvest_count},
        {"module": "Leaf Vision", "count": disease_count},
    ]

    return DashboardSummaryResponse(
        farmer_name=user.full_name,
        total_farms=len(farms),
        total_farm_area_hectares=total_area,
        primary_location=primary_location,
        current_crop=current_crop,
        weather_risk_level=latest_risk.overall_risk_level if latest_risk else None,
        next_expected_harvest_date=(
            latest_harvest.estimated_harvest_date if latest_harvest else None
        ),
        next_expected_harvest_crop=latest_harvest.crop_name if latest_harvest else None,
        current_weather=current_weather,
        weather_trends=weather_trends,
        crop_performance=crop_performance,
        market_price_trends=market_price_trends,
        historical_predictions=historical_predictions,
    )


def get_ai_insights(db: Session, user: UserRecord) -> list[InsightItem]:
    """Delegate insight generation to the modular central AI Insights engine."""
    return synthesize_ai_insights(db, user)


def get_prediction_history(
    db: Session, user: UserRecord, module: str | None = None
) -> list[PredictionHistoryItem]:
    """Return unified, reverse-chronological prediction records owned by the user."""
    items: list[PredictionHistoryItem] = []

    if module in (None, "", "crop"):
        rows = db.execute(
            select(CropRecommendation).where(CropRecommendation.user_id == user.id)
        ).scalars().all()
        for r in rows:
            items.append(
                PredictionHistoryItem(
                    id=r.id,
                    module="Crop Recommendation",
                    farm_id=r.farm_id,
                    title=f"Recommended: {r.recommended_crop}",
                    summary=f"Model {r.model_version}",
                    confidence_or_score=float(r.confidence),
                    created_at=r.created_at,
                )
            )

    if module in (None, "", "risk"):
        rows = db.execute(
            select(RiskPrediction).where(RiskPrediction.user_id == user.id)
        ).scalars().all()
        for r in rows:
            items.append(
                PredictionHistoryItem(
                    id=r.id,
                    module="Weather & Risk",
                    farm_id=r.farm_id,
                    title=f"Overall Risk: {r.overall_risk_level}",
                    summary=f"Methodology: {r.methodology_type}",
                    confidence_or_score=float(r.overall_risk_score),
                    created_at=r.created_at,
                )
            )

    if module in (None, "", "harvest"):
        rows = db.execute(
            select(HarvestPrediction).where(HarvestPrediction.user_id == user.id)
        ).scalars().all()
        for r in rows:
            items.append(
                PredictionHistoryItem(
                    id=r.id,
                    module="Harvest Prediction",
                    farm_id=r.farm_id,
                    title=f"{r.crop_name} Harvest ({r.estimated_harvest_date.isoformat()})",
                    summary=f"Duration {r.expected_duration_days} days",
                    confidence_or_score=float(r.predicted_yield) if r.predicted_yield else None,
                    created_at=r.created_at,
                )
            )

    if module in (None, "", "disease"):
        rows = db.execute(
            select(DiseasePrediction).where(DiseasePrediction.user_id == user.id)
        ).scalars().all()
        for r in rows:
            items.append(
                PredictionHistoryItem(
                    id=r.id,
                    module="Leaf Disease Detection",
                    farm_id=r.farm_id,
                    title=f"Screening: {r.predicted_label}",
                    summary=f"Model {r.model_version}",
                    confidence_or_score=float(r.confidence),
                    created_at=r.created_at,
                )
            )

    items.sort(key=lambda x: x.created_at, reverse=True)
    return items
