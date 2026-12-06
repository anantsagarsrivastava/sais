from __future__ import annotations

import logging
from typing import Any, Optional
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.helpers import (
    get_latest_farm_weather,
    get_owned_farm_or_404,
    list_user_farms,
    upsert_soil_information,
)
from app.integrations.open_meteo import fetch_open_meteo_weather, geocode_location
from app.models.farm import CropHistory, Farm, WeatherHistory
from app.schemas.farm import (
    CropHistoryCreate,
    CropHistoryResponse,
    FarmCreate,
    FarmResponse,
    FarmUpdate,
    SoilInformationResponse,
    SoilInformationSchema,
    WeatherSnapshotResponse,
)

logger = logging.getLogger("sais.farms")


def _extract_daily_forecast(raw_payload: Optional[dict[str, Any]]) -> list[dict[str, Any]]:
    if not raw_payload or "daily" not in raw_payload:
        return []
    daily = raw_payload["daily"]
    dates = daily.get("time") or []
    t_max = daily.get("temperature_2m_max") or []
    t_min = daily.get("temperature_2m_min") or []
    rain = daily.get("precipitation_sum") or []
    prob = daily.get("precipitation_probability_max") or []

    items = []
    for idx, day_str in enumerate(dates):
        items.append(
            {
                "date": day_str,
                "temp_max_c": t_max[idx] if idx < len(t_max) else None,
                "temp_min_c": t_min[idx] if idx < len(t_min) else None,
                "rainfall_mm": rain[idx] if idx < len(rain) else None,
                "rain_probability_pct": prob[idx] if idx < len(prob) else None,
            }
        )
    return items


def _weather_to_response(weather: WeatherHistory) -> WeatherSnapshotResponse:
    return WeatherSnapshotResponse(
        id=weather.id,
        farm_id=weather.farm_id,
        recorded_at=weather.recorded_at,
        temperature_c=float(weather.temperature_c),
        humidity_pct=float(weather.humidity_pct),
        rainfall_mm=float(weather.rainfall_mm),
        wind_speed_kmh=float(weather.wind_speed_kmh),
        rain_probability_pct=(
            float(weather.rain_probability_pct)
            if weather.rain_probability_pct is not None
            else None
        ),
        source=weather.source,
        daily_forecast=_extract_daily_forecast(weather.raw_payload),
    )


def _farm_to_response(db: Session, farm: Farm, include_history: bool = True) -> FarmResponse:
    soil_resp = None
    if farm.soil_info is not None:
        s = farm.soil_info
        soil_resp = SoilInformationResponse(
            id=s.id,
            farm_id=s.farm_id,
            soil_ph=float(s.soil_ph) if s.soil_ph is not None else None,
            nitrogen=float(s.nitrogen) if s.nitrogen is not None else None,
            phosphorus=float(s.phosphorus) if s.phosphorus is not None else None,
            potassium=float(s.potassium) if s.potassium is not None else None,
            organic_carbon=float(s.organic_carbon) if s.organic_carbon is not None else None,
            recorded_at=s.recorded_at,
        )

    history_resp: list[CropHistoryResponse] = []
    if include_history:
        stmt = (
            select(CropHistory)
            .where(CropHistory.farm_id == farm.id)
            .order_by(CropHistory.created_at.desc())
        )
        for ch in db.execute(stmt).scalars().all():
            history_resp.append(
                CropHistoryResponse(
                    id=ch.id,
                    farm_id=ch.farm_id,
                    crop_name=ch.crop_name,
                    season=ch.season,
                    sowing_date=ch.sowing_date,
                    harvest_date=ch.harvest_date,
                    actual_yield_kg_per_ha=(
                        float(ch.actual_yield_kg_per_ha)
                        if ch.actual_yield_kg_per_ha is not None
                        else None
                    ),
                    notes=ch.notes,
                    created_at=ch.created_at,
                )
            )

    latest_weather = get_latest_farm_weather(db, farm.id)
    return FarmResponse(
        id=farm.id,
        user_id=farm.user_id,
        farm_name=farm.farm_name,
        location=farm.location,
        state=farm.state,
        district=farm.district,
        latitude=farm.latitude,
        longitude=farm.longitude,
        farm_area_hectares=float(farm.farm_area_hectares),
        soil_type=farm.soil_type,
        irrigation_availability=farm.irrigation_availability,
        current_crop=farm.current_crop,
        previous_crop=farm.previous_crop,
        sowing_date=farm.sowing_date,
        growing_season=farm.growing_season,
        soil_info=soil_resp,
        crop_history=history_resp,
        latest_weather=_weather_to_response(latest_weather) if latest_weather else None,
        created_at=farm.created_at,
        updated_at=farm.updated_at,
    )


def _sync_farm_weather_internal(db: Session, farm: Farm) -> Optional[WeatherHistory]:
    """Geocode farm location if missing and persist a fresh Open-Meteo snapshot."""
    if farm.latitude is None or farm.longitude is None:
        geo = geocode_location(farm.location, district=farm.district, state=farm.state)
        if geo is None:
            return None
        farm.latitude = geo.latitude
        farm.longitude = geo.longitude

    observation = fetch_open_meteo_weather(farm.latitude, farm.longitude)
    weather = WeatherHistory(
        farm_id=farm.id,
        temperature_c=observation.temperature_c,
        humidity_pct=observation.humidity_pct,
        rainfall_mm=observation.rainfall_mm,
        wind_speed_kmh=observation.wind_speed_kmh,
        rain_probability_pct=observation.rain_probability_pct,
        source="open-meteo",
        raw_payload=observation.raw_payload,
    )
    db.add(weather)
    db.flush()
    return weather


def get_farms(db: Session, user_id: str) -> list[FarmResponse]:
    farms = list_user_farms(db, user_id)
    return [_farm_to_response(db, farm, include_history=True) for farm in farms]


def get_farm_detail(db: Session, farm_id: str, user_id: str) -> FarmResponse:
    farm = get_owned_farm_or_404(db, farm_id, user_id)
    return _farm_to_response(db, farm, include_history=True)


def create_farm(db: Session, user_id: str, payload: FarmCreate) -> FarmResponse:
    farm = Farm(
        user_id=user_id,
        farm_name=payload.farm_name,
        location=payload.location,
        state=payload.state,
        district=payload.district,
        farm_area_hectares=payload.farm_area_hectares,
        soil_type=payload.soil_type.strip() if payload.soil_type else None,
        irrigation_availability=(
            payload.irrigation_availability.strip()
            if payload.irrigation_availability
            else None
        ),
        current_crop=payload.current_crop.strip() if payload.current_crop else None,
        previous_crop=payload.previous_crop.strip() if payload.previous_crop else None,
        sowing_date=payload.sowing_date,
        growing_season=payload.growing_season.strip() if payload.growing_season else None,
    )
    db.add(farm)
    db.flush()

    if any(
        val is not None
        for val in (
            payload.soil_ph,
            payload.nitrogen,
            payload.phosphorus,
            payload.potassium,
            payload.organic_carbon,
        )
    ):
        upsert_soil_information(
            db,
            farm,
            soil_ph=payload.soil_ph,
            nitrogen=payload.nitrogen,
            phosphorus=payload.phosphorus,
            potassium=payload.potassium,
            organic_carbon=payload.organic_carbon,
        )

    if payload.auto_fetch_weather:
        try:
            _sync_farm_weather_internal(db, farm)
        except Exception as exc:
            logger.warning("Auto weather sync skipped for farm %s: %s", farm.id, exc)

    db.commit()
    db.refresh(farm)
    return _farm_to_response(db, get_owned_farm_or_404(db, farm.id, user_id))


def update_farm(
    db: Session, farm_id: str, user_id: str, payload: FarmUpdate
) -> FarmResponse:
    farm = get_owned_farm_or_404(db, farm_id, user_id)
    updates = payload.model_dump(exclude_unset=True)
    location_changed = any(k in updates for k in ("location", "state", "district"))

    for field, value in updates.items():
        if isinstance(value, str):
            value = value.strip() or None
        setattr(farm, field, value)

    if location_changed:
        # Clear stale coordinates so next weather sync re-geocodes cleanly
        farm.latitude = None
        farm.longitude = None

    db.commit()
    return _farm_to_response(db, get_owned_farm_or_404(db, farm.id, user_id))


def delete_farm(db: Session, farm_id: str, user_id: str) -> None:
    farm = get_owned_farm_or_404(db, farm_id, user_id)
    db.delete(farm)
    db.commit()


def update_farm_soil(
    db: Session, farm_id: str, user_id: str, payload: SoilInformationSchema
) -> SoilInformationResponse:
    farm = get_owned_farm_or_404(db, farm_id, user_id)
    soil = upsert_soil_information(
        db,
        farm,
        soil_ph=payload.soil_ph,
        nitrogen=payload.nitrogen,
        phosphorus=payload.phosphorus,
        potassium=payload.potassium,
        organic_carbon=payload.organic_carbon,
    )
    db.commit()
    db.refresh(soil)
    return SoilInformationResponse(
        id=soil.id,
        farm_id=soil.farm_id,
        soil_ph=float(soil.soil_ph) if soil.soil_ph is not None else None,
        nitrogen=float(soil.nitrogen) if soil.nitrogen is not None else None,
        phosphorus=float(soil.phosphorus) if soil.phosphorus is not None else None,
        potassium=float(soil.potassium) if soil.potassium is not None else None,
        organic_carbon=float(soil.organic_carbon) if soil.organic_carbon is not None else None,
        recorded_at=soil.recorded_at,
    )


def add_crop_history(
    db: Session, farm_id: str, user_id: str, payload: CropHistoryCreate
) -> CropHistoryResponse:
    farm = get_owned_farm_or_404(db, farm_id, user_id)
    record = CropHistory(
        farm_id=farm.id,
        crop_name=payload.crop_name.strip(),
        season=payload.season.strip() if payload.season else None,
        sowing_date=payload.sowing_date,
        harvest_date=payload.harvest_date,
        actual_yield_kg_per_ha=payload.actual_yield_kg_per_ha,
        notes=payload.notes.strip() if payload.notes else None,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return CropHistoryResponse(
        id=record.id,
        farm_id=record.farm_id,
        crop_name=record.crop_name,
        season=record.season,
        sowing_date=record.sowing_date,
        harvest_date=record.harvest_date,
        actual_yield_kg_per_ha=(
            float(record.actual_yield_kg_per_ha)
            if record.actual_yield_kg_per_ha is not None
            else None
        ),
        notes=record.notes,
        created_at=record.created_at,
    )


def sync_farm_weather(
    db: Session, farm_id: str, user_id: str
) -> WeatherSnapshotResponse:
    farm = get_owned_farm_or_404(db, farm_id, user_id)
    try:
        weather = _sync_farm_weather_internal(db, farm)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Unable to retrieve weather from Open-Meteo: {exc}",
        ) from exc

    if weather is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Could not geocode this farm location. Try adding a major city or district name.",
        )

    db.commit()
    db.refresh(weather)
    return _weather_to_response(weather)
