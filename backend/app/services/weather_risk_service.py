from __future__ import annotations

from typing import Any
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.helpers import get_latest_farm_weather, get_owned_farm_or_404
from app.ml.risk_analyzer import (
    METHODOLOGY_NOTICE,
    analyze_agricultural_risks,
)
from app.models.farm import WeatherHistory
from app.models.predictions import RiskPrediction
from app.schemas.weather_risk import (
    FarmWeatherForecastResponse,
    RiskAnalyzeRequest,
    RiskPredictionResponse,
)
from app.services import farm_service


def _extract_forecast_with_wind(raw_payload: dict[str, Any] | None) -> list[dict[str, Any]]:
    if not raw_payload or "daily" not in raw_payload:
        return []
    daily = raw_payload["daily"]
    dates = daily.get("time") or []
    t_max = daily.get("temperature_2m_max") or []
    t_min = daily.get("temperature_2m_min") or []
    rain = daily.get("precipitation_sum") or []
    prob = daily.get("precipitation_probability_max") or []
    wind = daily.get("wind_speed_10m_max") or []

    rows = []
    for idx, d_str in enumerate(dates):
        rows.append(
            {
                "date": d_str,
                "temp_max_c": t_max[idx] if idx < len(t_max) else None,
                "temp_min_c": t_min[idx] if idx < len(t_min) else None,
                "rainfall_mm": rain[idx] if idx < len(rain) else None,
                "rain_probability_pct": prob[idx] if idx < len(prob) else None,
                "wind_speed_max_kmh": wind[idx] if idx < len(wind) else None,
            }
        )
    return rows


def get_farm_weather_and_forecast(
    db: Session, farm_id: str, user_id: str, force_sync: bool = True
) -> FarmWeatherForecastResponse:
    farm = get_owned_farm_or_404(db, farm_id, user_id)
    if force_sync:
        farm_service.sync_farm_weather(db, farm_id, user_id)
        db.refresh(farm)

    latest = get_latest_farm_weather(db, farm.id)
    if latest is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No weather snapshot available for this farm yet.",
        )

    return FarmWeatherForecastResponse(
        farm_id=farm.id,
        farm_name=farm.farm_name,
        location=f"{farm.location} ({farm.district}, {farm.state})",
        latitude=farm.latitude,
        longitude=farm.longitude,
        temperature_c=float(latest.temperature_c),
        humidity_pct=float(latest.humidity_pct),
        rainfall_mm=float(latest.rainfall_mm),
        wind_speed_kmh=float(latest.wind_speed_kmh),
        rain_probability_pct=(
            float(latest.rain_probability_pct)
            if latest.rain_probability_pct is not None
            else None
        ),
        source=latest.source,
        recorded_at=latest.recorded_at,
        daily_forecast=_extract_forecast_with_wind(latest.raw_payload),
    )


def analyze_farm_risk(
    db: Session, user_id: str, payload: RiskAnalyzeRequest
) -> RiskPredictionResponse:
    farm = get_owned_farm_or_404(db, payload.farm_id, user_id)

    weather: WeatherHistory | None = None
    if payload.refresh_weather:
        try:
            farm_service.sync_farm_weather(db, farm.id, user_id)
            db.refresh(farm)
        except HTTPException:
            # Fall back to cached snapshot if live API temporarily fails
            pass

    weather = get_latest_farm_weather(db, farm.id)
    if weather is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Unable to retrieve Open-Meteo weather for this farm. Check farm location and try again.",
        )

    daily_forecast = _extract_forecast_with_wind(weather.raw_payload)
    analysis = analyze_agricultural_risks(
        temperature_c=float(weather.temperature_c),
        humidity_pct=float(weather.humidity_pct),
        rainfall_mm=float(weather.rainfall_mm),
        wind_speed_kmh=float(weather.wind_speed_kmh),
        daily_forecast=daily_forecast,
        irrigation_availability=farm.irrigation_availability,
        soil_type=farm.soil_type,
    )

    record = RiskPrediction(
        user_id=user_id,
        farm_id=farm.id,
        overall_risk_level=analysis["overall_risk_level"],
        overall_risk_score=analysis["overall_risk_score"],
        drought_risk=analysis["drought_risk"],
        waterlogging_risk=analysis["waterlogging_risk"],
        heat_stress_risk=analysis["heat_stress_risk"],
        wind_damage_risk=analysis["wind_damage_risk"],
        fungal_condition_risk=analysis["fungal_condition_risk"],
        recommendations=analysis["recommendations"],
        methodology_type=analysis["methodology_type"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return RiskPredictionResponse(
        id=record.id,
        farm_id=farm.id,
        farm_name=farm.farm_name,
        overall_risk_level=record.overall_risk_level,
        overall_risk_score=float(record.overall_risk_score),
        drought_risk=record.drought_risk,
        waterlogging_risk=record.waterlogging_risk,
        heat_stress_risk=record.heat_stress_risk,
        wind_damage_risk=record.wind_damage_risk,
        fungal_condition_risk=record.fungal_condition_risk,
        recommendations=record.recommendations,
        methodology_type=record.methodology_type,
        methodology_notice=METHODOLOGY_NOTICE,
        weather_snapshot={
            "temperature_c": float(weather.temperature_c),
            "humidity_pct": float(weather.humidity_pct),
            "rainfall_mm": float(weather.rainfall_mm),
            "wind_speed_kmh": float(weather.wind_speed_kmh),
            "rain_probability_pct": (
                float(weather.rain_probability_pct)
                if weather.rain_probability_pct is not None
                else None
            ),
            "recorded_at": weather.recorded_at.isoformat(),
            "daily_forecast": daily_forecast,
        },
        created_at=record.created_at,
    )


def get_farm_risk_history(
    db: Session, farm_id: str, user_id: str
) -> list[RiskPredictionResponse]:
    farm = get_owned_farm_or_404(db, farm_id, user_id)
    rows = (
        db.execute(
            select(RiskPrediction)
            .where(RiskPrediction.farm_id == farm.id, RiskPrediction.user_id == user_id)
            .order_by(RiskPrediction.created_at.desc())
            .limit(20)
        )
        .scalars()
        .all()
    )
    return [
        RiskPredictionResponse(
            id=r.id,
            farm_id=farm.id,
            farm_name=farm.farm_name,
            overall_risk_level=r.overall_risk_level,
            overall_risk_score=float(r.overall_risk_score),
            drought_risk=r.drought_risk,
            waterlogging_risk=r.waterlogging_risk,
            heat_stress_risk=r.heat_stress_risk,
            wind_damage_risk=r.wind_damage_risk,
            fungal_condition_risk=r.fungal_condition_risk,
            recommendations=r.recommendations,
            methodology_type=r.methodology_type,
            methodology_notice=METHODOLOGY_NOTICE,
            weather_snapshot={},
            created_at=r.created_at,
        )
        for r in rows
    ]
