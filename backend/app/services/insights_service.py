"""
Modular Central AI Insights Engine.

Synthesizes actionable agricultural insights strictly from persisted, real database
records across all 6 SAIS modules:
1. My Farm & Soil Information
2. AI Crop Recommendation
3. Weather & Agricultural Risk Analysis
4. Crop Market Intelligence
5. Harvest Prediction
6. AI Leaf Disease Detection

Never fabricates missing predictions or unrecorded metrics.
"""

from __future__ import annotations

from datetime import date
from typing import Protocol
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.store import UserRecord
from app.db.helpers import get_latest_farm_weather, list_user_farms
from app.models.farm import Farm
from app.models.predictions import (
    CropRecommendation,
    DiseasePrediction,
    HarvestPrediction,
    MarketPrice,
    RiskPrediction,
)
from app.schemas.dashboard import InsightItem


class InsightProvider(Protocol):
    """Modular extension point allowing future AI models to emit structured insights."""

    def generate(self, db: Session, user: UserRecord, farms: list[Farm]) -> list[InsightItem]: ...


class FarmSoilWeatherProvider:
    """Combines farm soil metrics, Open-Meteo weather, and RiskPrediction outputs."""

    def generate(self, db: Session, user: UserRecord, farms: list[Farm]) -> list[InsightItem]:
        items: list[InsightItem] = []

        for farm in farms[:3]:
            soil = farm.soil_info
            if soil is None:
                items.append(
                    InsightItem(
                        category="Soil Profile",
                        severity="info",
                        title=f"Add soil test values for {farm.farm_name}",
                        message=(
                            f"{farm.farm_name} has no recorded NPK or pH measurements yet. "
                            "Updating soil info unlocks farm-linked crop recommendations."
                        ),
                        source_module="My Farm",
                    )
                )
            elif soil.soil_ph is not None:
                ph_val = float(soil.soil_ph)
                if ph_val < 5.5:
                    items.append(
                        InsightItem(
                            category="Soil Health",
                            severity="warning",
                            title=f"Acidic soil pH ({ph_val:.1f}) on {farm.farm_name}",
                            message=(
                                "Soil pH below 5.5 can limit phosphorus availability. "
                                "Verify lime or amendment requirements with local soil guidance."
                            ),
                            source_module="My Farm",
                        )
                    )
                elif ph_val > 8.2:
                    items.append(
                        InsightItem(
                            category="Soil Health",
                            severity="warning",
                            title=f"Alkaline soil pH ({ph_val:.1f}) on {farm.farm_name}",
                            message=(
                                "Soil pH above 8.2 can reduce micronutrient uptake (iron/zinc). "
                                "Consider gypsum or organic matter management."
                            ),
                            source_module="My Farm",
                        )
                    )

            weather = get_latest_farm_weather(db, farm.id)
            latest_risk = db.execute(
                select(RiskPrediction)
                .where(RiskPrediction.farm_id == farm.id, RiskPrediction.user_id == user.id)
                .order_by(RiskPrediction.created_at.desc())
                .limit(1)
            ).scalar_one_or_none()

            crop_label = farm.current_crop or "active crop"
            if latest_risk is not None:
                high_or_med = []
                for key, label in (
                    ("drought_risk", "drought"),
                    ("waterlogging_risk", "waterlogging"),
                    ("heat_stress_risk", "heat stress"),
                    ("wind_damage_risk", "wind damage"),
                    ("fungal_condition_risk", "fungal-favourable conditions"),
                ):
                    detail = getattr(latest_risk, key) or {}
                    if detail.get("level") in ("Medium", "High"):
                        high_or_med.append(f"{label} ({detail.get('level')})")

                if high_or_med:
                    items.append(
                        InsightItem(
                            category="Weather & Risk Synthesis",
                            severity="warning"
                            if latest_risk.overall_risk_level == "Medium"
                            else "critical",
                            title=f"{latest_risk.overall_risk_level} weather risk on {farm.farm_name}",
                            message=(
                                f"Your {crop_label} farm ({farm.farm_name}) shows elevated "
                                f"{', '.join(high_or_med)} indicators. "
                                + (
                                    latest_risk.recommendations[0]
                                    if latest_risk.recommendations
                                    else "Inspect field drainage and foliage regularly."
                                )
                            ),
                            source_module="Weather & Risk",
                        )
                    )
                else:
                    items.append(
                        InsightItem(
                            category="Weather & Risk Synthesis",
                            severity="positive",
                            title=f"Low weather stress on {farm.farm_name}",
                            message=(
                                f"Latest risk assessment ({latest_risk.overall_risk_score}/100) "
                                "shows low drought, waterlogging, heat, wind, and fungal-condition scores."
                            ),
                            source_module="Weather & Risk",
                        )
                    )
            elif weather is not None:
                hum = float(weather.humidity_pct)
                rain = float(weather.rainfall_mm)
                temp = float(weather.temperature_c)
                if hum >= 82 and rain >= 10:
                    items.append(
                        InsightItem(
                            category="Weather Observation",
                            severity="warning",
                            title=f"High humidity & rainfall on {farm.farm_name}",
                            message=(
                                f"Observed {hum:.0f}% humidity and {rain:.1f} mm precipitation. "
                                "Monitor drainage and run Weather & Risk Analysis for 7-day projections."
                            ),
                            source_module="My Farm",
                        )
                    )
                elif temp >= 38:
                    items.append(
                        InsightItem(
                            category="Heat Alert",
                            severity="warning",
                            title=f"Elevated temperature ({temp:.1f}°C) at {farm.farm_name}",
                            message="Review irrigation timing for heat-sensitive growth stages.",
                            source_module="My Farm",
                        )
                    )

        return items


class CropAndHarvestProvider:
    """Combines CropRecommendation and HarvestPrediction outputs with farm records."""

    def generate(self, db: Session, user: UserRecord, farms: list[Farm]) -> list[InsightItem]:
        items: list[InsightItem] = []

        latest_rec = db.execute(
            select(CropRecommendation)
            .where(CropRecommendation.user_id == user.id)
            .order_by(CropRecommendation.created_at.desc())
            .limit(1)
        ).scalar_one_or_none()
        if latest_rec is not None:
            items.append(
                InsightItem(
                    category="Crop Recommendation",
                    severity="positive",
                    title=f"Top ML crop match: {latest_rec.recommended_crop.title()}",
                    message=(
                        f"Confidence {float(latest_rec.confidence) * 100:.1f}% "
                        f"({latest_rec.model_version}). Compare current mandi prices before final sowing."
                    ),
                    source_module="Crop Recommendation",
                )
            )

        latest_harvest = db.execute(
            select(HarvestPrediction)
            .where(HarvestPrediction.user_id == user.id)
            .order_by(HarvestPrediction.created_at.desc())
            .limit(1)
        ).scalar_one_or_none()
        if latest_harvest is not None:
            days_left = (latest_harvest.estimated_harvest_date - date.today()).days
            timing_phrase = (
                f"in {days_left} days"
                if days_left > 0
                else ("estimated today" if days_left == 0 else f"{abs(days_left)} days past target window")
            )
            yield_text = (
                f" Predicted yield baseline: {float(latest_harvest.predicted_yield):.0f} kg/ha."
                if latest_harvest.predicted_yield is not None
                else ""
            )
            items.append(
                InsightItem(
                    category="Harvest Timeline",
                    severity="info",
                    title=f"{latest_harvest.crop_name} harvest {timing_phrase}",
                    message=(
                        f"Estimated harvest date is {latest_harvest.estimated_harvest_date.isoformat()} "
                        f"({latest_harvest.expected_duration_days}-day cycle).{yield_text}"
                    ),
                    source_module="Harvest Prediction",
                )
            )

        return items


class MarketAndLeafHealthProvider:
    """Combines MarketPrice trends and PyTorch Leaf Disease scans."""

    def generate(self, db: Session, user: UserRecord, farms: list[Farm]) -> list[InsightItem]:
        items: list[InsightItem] = []

        # Match farm crops against authentic MarketPrice records if present
        crop_candidates = [f.current_crop for f in farms if f.current_crop]
        for crop_name in crop_candidates[:2]:
            matched_prices = (
                db.execute(
                    select(MarketPrice)
                    .where(MarketPrice.crop_name.ilike(f"%{crop_name.strip()}%"))
                    .order_by(MarketPrice.price_date.desc())
                    .limit(10)
                )
                .scalars()
                .all()
            )
            if matched_prices:
                latest_mp = matched_prices[0]
                modals = [float(p.modal_price) for p in matched_prices]
                items.append(
                    InsightItem(
                        category="Market Intelligence",
                        severity="info",
                        title=f"Mandi signal for {latest_mp.crop_name}",
                        message=(
                            f"Latest modal price in {latest_mp.market_name or latest_mp.state} is "
                            f"₹{float(latest_mp.modal_price):.0f}/qtl (recent observed range "
                            f"₹{min(modals):.0f}–₹{max(modals):.0f})."
                        ),
                        source_module="Market Intelligence",
                    )
                )

        latest_disease = db.execute(
            select(DiseasePrediction)
            .where(DiseasePrediction.user_id == user.id)
            .order_by(DiseasePrediction.created_at.desc())
            .limit(1)
        ).scalar_one_or_none()
        if latest_disease is not None:
            advisory = latest_disease.advisory_snapshot or {}
            display = advisory.get("display_name", latest_disease.predicted_label)
            is_healthy = bool(advisory.get("is_healthy", "healthy" in latest_disease.predicted_label.lower()))
            conf_pct = float(latest_disease.confidence) * 100.0
            warn_note = (
                " Low-confidence alert (<70%) — verify with a clearer photo or agronomist."
                if latest_disease.low_confidence_warning
                else " Visual screening is advisory only; confirm in the field."
            )
            items.append(
                InsightItem(
                    category="Leaf Health Screening",
                    severity="positive" if is_healthy else "warning",
                    title=f"Latest leaf scan: {display}",
                    message=f"Confidence {conf_pct:.1f}%.{warn_note}",
                    source_module="Leaf Disease Detection",
                )
            )

        return items


DEFAULT_INSIGHT_PROVIDERS: tuple[InsightProvider, ...] = (
    FarmSoilWeatherProvider(),
    CropAndHarvestProvider(),
    MarketAndLeafHealthProvider(),
)


def synthesize_ai_insights(
    db: Session,
    user: UserRecord,
    providers: tuple[InsightProvider, ...] = DEFAULT_INSIGHT_PROVIDERS,
) -> list[InsightItem]:
    """Run all registered modular insight providers across the user's real records."""
    farms = list_user_farms(db, user.id)
    if not farms:
        # Still check if user ran standalone manual predictions without creating a farm
        standalone: list[InsightItem] = []
        for provider in providers[1:]:
            standalone.extend(provider.generate(db, user, farms))
        return standalone

    insights: list[InsightItem] = []
    for provider in providers:
        insights.extend(provider.generate(db, user, farms))
    return insights
