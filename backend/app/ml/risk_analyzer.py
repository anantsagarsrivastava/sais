"""
Module 5: Weather & Agricultural Risk Analyzer (Rule-Based Prototype).

Note on Transparency:
No labelled historical farm-level agricultural disaster dataset is bundled in SAIS.
Therefore, this module implements a clearly identified `rule_based_prototype`
that evaluates meteorological stress indicators from Open-Meteo current and 7-day
forecast metrics. It never claims to be a trained ML classifier and never claims
that weather conditions prove a plant disease is present.
"""

from __future__ import annotations

from typing import Any, Optional


METHODOLOGY_TYPE = "rule_based_prototype"
METHODOLOGY_NOTICE = (
    "Rule-Based Prototype: Risk levels are computed from live Open-Meteo forecast metrics "
    "and general agronomic stress heuristics, not a trained disaster ML model. "
    "Favourable weather conditions indicate elevated monitoring priority only and do not "
    "prove a disease or crop loss is present."
)


def _score_to_level(score: float) -> str:
    if score >= 65.0:
        return "High"
    if score >= 35.0:
        return "Medium"
    return "Low"


def analyze_agricultural_risks(
    *,
    temperature_c: float,
    humidity_pct: float,
    rainfall_mm: float,
    wind_speed_kmh: float,
    daily_forecast: list[dict[str, Any]],
    irrigation_availability: Optional[str] = None,
    soil_type: Optional[str] = None,
) -> dict[str, Any]:
    """
    Compute individual and overall agricultural weather risk indicators across 5 dimensions:
    1. Drought Risk
    2. Waterlogging Risk
    3. Heat Stress
    4. Wind Damage
    5. Fungal Disease-Favourable Conditions
    """
    # Aggregate 7-day forecast summaries (fall back to current observation when forecast empty)
    forecast_temps_max = [
        float(d["temp_max_c"]) for d in daily_forecast if d.get("temp_max_c") is not None
    ]
    forecast_rain_list = [
        float(d["rainfall_mm"]) for d in daily_forecast if d.get("rainfall_mm") is not None
    ]
    forecast_wind_max = [
        float(d["wind_speed_max_kmh"])
        for d in daily_forecast
        if d.get("wind_speed_max_kmh") is not None
    ]

    seven_day_rain_total = sum(forecast_rain_list) if forecast_rain_list else rainfall_mm
    peak_temp_c = max(forecast_temps_max) if forecast_temps_max else temperature_c
    max_daily_rain_mm = max(forecast_rain_list) if forecast_rain_list else rainfall_mm
    peak_wind_kmh = max(forecast_wind_max) if forecast_wind_max else wind_speed_kmh

    irrig_text = (irrigation_availability or "").lower()
    is_rainfed = "rain" in irrig_text or not irrig_text
    soil_text = (soil_type or "").lower()
    is_clay_heavy = "clay" in soil_text or "black" in soil_text

    # 1. Drought Risk (low 7-day rain + warm temps + low humidity + rainfed penalty)
    drought_score = 10.0
    if seven_day_rain_total < 5.0:
        drought_score += 38.0
    elif seven_day_rain_total < 15.0:
        drought_score += 20.0
    if peak_temp_c >= 34.0:
        drought_score += 18.0
    if humidity_pct < 40.0:
        drought_score += 15.0
    if is_rainfed:
        drought_score += 12.0
    drought_score = min(100.0, round(drought_score, 1))
    drought_level = _score_to_level(drought_score)
    drought_rationale = (
        f"7-day projected rainfall is {seven_day_rain_total:.1f} mm with peak temp "
        f"{peak_temp_c:.1f}°C and {humidity_pct:.0f}% humidity"
        + (" (rainfed / unverified irrigation)." if is_rainfed else " (irrigation available).")
    )

    # 2. Waterlogging Risk (heavy single-day or cumulative rain + heavy soil penalty)
    waterlog_score = 5.0
    if max_daily_rain_mm >= 50.0:
        waterlog_score += 50.0
    elif max_daily_rain_mm >= 25.0:
        waterlog_score += 30.0
    elif seven_day_rain_total >= 90.0:
        waterlog_score += 28.0
    if is_clay_heavy and seven_day_rain_total >= 30.0:
        waterlog_score += 18.0
    if humidity_pct >= 85.0 and rainfall_mm > 5.0:
        waterlog_score += 10.0
    waterlog_score = min(100.0, round(waterlog_score, 1))
    waterlog_level = _score_to_level(waterlog_score)
    waterlog_rationale = (
        f"Peak daily forecast rainfall is {max_daily_rain_mm:.1f} mm "
        f"(7-day total {seven_day_rain_total:.1f} mm)"
        + (" on low-permeability clay/black soil." if is_clay_heavy else ".")
    )

    # 3. Heat Stress Risk
    heat_score = 5.0
    if peak_temp_c >= 42.0:
        heat_score += 75.0
    elif peak_temp_c >= 38.0:
        heat_score += 52.0
    elif peak_temp_c >= 34.0:
        heat_score += 28.0
    elif peak_temp_c >= 30.0:
        heat_score += 12.0
    if humidity_pct < 35.0 and peak_temp_c >= 35.0:
        heat_score += 12.0
    heat_score = min(100.0, round(heat_score, 1))
    heat_level = _score_to_level(heat_score)
    heat_rationale = (
        f"Current temperature is {temperature_c:.1f}°C with a 7-day peak of {peak_temp_c:.1f}°C."
    )

    # 4. Wind Damage Risk
    wind_score = 5.0
    if peak_wind_kmh >= 55.0:
        wind_score += 75.0
    elif peak_wind_kmh >= 38.0:
        wind_score += 48.0
    elif peak_wind_kmh >= 24.0:
        wind_score += 22.0
    wind_score = min(100.0, round(wind_score, 1))
    wind_level = _score_to_level(wind_score)
    wind_rationale = (
        f"Current wind speed is {wind_speed_kmh:.1f} km/h with forecast gusts/max up to "
        f"{peak_wind_kmh:.1f} km/h."
    )

    # 5. Fungal Disease-Favourable Conditions (warm + high humidity + moisture)
    fungal_score = 8.0
    if humidity_pct >= 85.0:
        fungal_score += 42.0
    elif humidity_pct >= 72.0:
        fungal_score += 24.0
    if 18.0 <= temperature_c <= 30.0 and humidity_pct >= 75.0:
        fungal_score += 18.0
    if seven_day_rain_total >= 20.0:
        fungal_score += 15.0
    fungal_score = min(100.0, round(fungal_score, 1))
    fungal_level = _score_to_level(fungal_score)
    fungal_rationale = (
        f"Observed {humidity_pct:.0f}% relative humidity at {temperature_c:.1f}°C with "
        f"{seven_day_rain_total:.1f} mm 7-day rain. Indicates weather suitability only, not confirmed infection."
    )

    # Overall score = weighted blend emphasizing highest active stress
    scores = [drought_score, waterlog_score, heat_score, wind_score, fungal_score]
    overall_score = round(0.6 * max(scores) + 0.4 * (sum(scores) / len(scores)), 1)
    overall_level = _score_to_level(overall_score)

    # Targeted Precautions (non-prescriptive, practical field checks)
    precautions: list[str] = []
    if drought_level in ("Medium", "High"):
        precautions.append(
            "Low projected rainfall: prioritize morning/evening irrigation scheduling and moisture-conserving mulching."
        )
    if waterlog_level in ("Medium", "High"):
        precautions.append(
            "Elevated rainfall expected: inspect field drainage channels and bund outlets to prevent standing water."
        )
    if heat_level in ("Medium", "High"):
        precautions.append(
            "High temperature forecast: avoid midday foliar sprays and monitor sensitive flowering/fruiting stages."
        )
    if wind_level in ("Medium", "High"):
        precautions.append(
            "Strong winds forecast: verify support stakes for tall/trellised crops and delay spraying operations."
        )
    if fungal_level in ("Medium", "High"):
        precautions.append(
            "Humid conditions favour foliar pathogens: inspect lower leaves for early spots and improve canopy airflow."
        )
    if not precautions:
        precautions.append(
            "Forecast conditions are currently within low-stress bounds. Continue routine field monitoring."
        )

    return {
        "overall_risk_level": overall_level,
        "overall_risk_score": overall_score,
        "drought_risk": {
            "name": "Drought Risk",
            "score": drought_score,
            "level": drought_level,
            "rationale": drought_rationale,
        },
        "waterlogging_risk": {
            "name": "Waterlogging Risk",
            "score": waterlog_score,
            "level": waterlog_level,
            "rationale": waterlog_rationale,
        },
        "heat_stress_risk": {
            "name": "Heat Stress",
            "score": heat_score,
            "level": heat_level,
            "rationale": heat_rationale,
        },
        "wind_damage_risk": {
            "name": "Wind Damage",
            "score": wind_score,
            "level": wind_level,
            "rationale": wind_rationale,
        },
        "fungal_condition_risk": {
            "name": "Fungal Disease-Favourable Conditions",
            "score": fungal_score,
            "level": fungal_level,
            "rationale": fungal_rationale,
        },
        "recommendations": precautions,
        "methodology_type": METHODOLOGY_TYPE,
        "methodology_notice": METHODOLOGY_NOTICE,
    }
