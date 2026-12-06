from __future__ import annotations

import json
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any, Optional

import joblib
import pandas as pd

from app.core.config import ROOT_DIR

ARTIFACT_DIR = ROOT_DIR / "trained_models" / "harvest_prediction"
MODEL_PATH = ARTIFACT_DIR / "best_model.joblib"
REPORT_PATH = ARTIFACT_DIR / "model_report.json"

# Typical agronomic maturity windows (min_days, typical_days, max_days)
CROP_DURATION_DAYS: dict[str, tuple[int, int, int]] = {
    "Rice, paddy": (105, 125, 150),
    "Wheat": (110, 130, 155),
    "Maize": (90, 110, 130),
    "Potatoes": (85, 105, 125),
    "Soybeans": (95, 115, 135),
    "Sorghum": (95, 115, 135),
    "Sweet potatoes": (100, 120, 150),
    "Cassava": (240, 290, 360),
    "Yams": (210, 250, 300),
    "Plantains and others": (270, 330, 390),
    "Tomato": (70, 85, 105),
    "Cotton": (150, 175, 200),
    "Chickpea": (95, 115, 135),
    "Onion": (100, 125, 150),
    "Sugarcane": (300, 360, 420),
}

CROP_ALIASES: dict[str, str] = {
    "rice": "Rice, paddy",
    "paddy": "Rice, paddy",
    "rice, paddy": "Rice, paddy",
    "wheat": "Wheat",
    "maize": "Maize",
    "corn": "Maize",
    "potato": "Potatoes",
    "potatoes": "Potatoes",
    "soybean": "Soybeans",
    "soybeans": "Soybeans",
    "sorghum": "Sorghum",
    "jowar": "Sorghum",
    "sweet potato": "Sweet potatoes",
    "sweet potatoes": "Sweet potatoes",
    "cassava": "Cassava",
    "tapioca": "Cassava",
    "yam": "Yams",
    "yams": "Yams",
    "plantain": "Plantains and others",
    "plantains": "Plantains and others",
    "banana": "Plantains and others",
    "tomato": "Tomato",
    "cotton": "Cotton",
    "chickpea": "Chickpea",
    "onion": "Onion",
    "sugarcane": "Sugarcane",
}


class HarvestModelNotFoundError(RuntimeError):
    """Raised when the trained harvest regression artifact is missing."""


@lru_cache(maxsize=1)
def _load_bundle() -> dict[str, Any]:
    if not MODEL_PATH.exists():
        raise HarvestModelNotFoundError(
            "Trained harvest prediction model not found. "
            "Run `python ml_pipelines/harvest_prediction/train.py` first."
        )
    return joblib.load(MODEL_PATH)


@lru_cache(maxsize=1)
def get_model_report() -> dict[str, Any]:
    if not REPORT_PATH.exists():
        raise HarvestModelNotFoundError(
            "Harvest model evaluation report not found. "
            "Run `python ml_pipelines/harvest_prediction/train.py` first."
        )
    return json.loads(REPORT_PATH.read_text(encoding="utf-8"))


def normalize_crop_name(raw_crop: str) -> str:
    key = raw_crop.strip().lower()
    if key in CROP_ALIASES:
        return CROP_ALIASES[key]
    return raw_crop.strip().title()


def predict_harvest(
    *,
    crop_type: str,
    sowing_date: date,
    country_area: str = "India",
    avg_temp_c: Optional[float] = None,
    annual_rainfall_mm: Optional[float] = None,
    irrigation_availability: Optional[str] = None,
    soil_ph: Optional[float] = None,
) -> dict[str, Any]:
    """
    Estimate harvest date, crop duration, and ML-predicted yield (where trained data exists)
    with explicit uncertainty intervals and influencing-factor explanations.
    """
    bundle = _load_bundle()
    canonical_crop = normalize_crop_name(crop_type)

    # 1. Estimate Crop Duration & Harvest Window
    min_d, typ_d, max_d = CROP_DURATION_DAYS.get(canonical_crop, (95, 115, 140))
    temp_val = avg_temp_c if avg_temp_c is not None else 25.0
    rain_val = annual_rainfall_mm if annual_rainfall_mm is not None else 1100.0

    # Gentle thermal-time adjustment within [min_d, max_d]
    temp_shift = 0
    if temp_val >= 30.0:
        temp_shift = -5
    elif temp_val <= 17.0:
        temp_shift = 7

    irrig_lower = (irrigation_availability or "").lower()
    irrig_shift = 3 if ("rain" in irrig_lower or not irrig_lower) else 0

    adjusted_days = max(min_d, min(max_d, typ_d + temp_shift + irrig_shift))
    estimated_harvest_date = sowing_date + timedelta(days=adjusted_days)
    earliest_date = sowing_date + timedelta(days=min_d)
    latest_date = sowing_date + timedelta(days=max_d)

    # 2. ML Yield Regression (strictly when crop is among the 10 trained FAO classes)
    trained_crops: list[str] = bundle["crops"]
    countries: list[str] = bundle["countries"]
    matched_area = country_area.strip() if country_area.strip() in countries else "India"

    predicted_yield: Optional[float] = None
    uncertainty_range: Optional[dict[str, Any]] = None
    yield_note: str

    if canonical_crop in trained_crops:
        pesticides_default = bundle["median_pesticides_by_area"].get(
            matched_area, bundle["global_median_pesticides"]
        )
        row_df = pd.DataFrame(
            [
                {
                    "Area": matched_area,
                    "Item": canonical_crop,
                    "average_rain_fall_mm_per_year": float(rain_val),
                    "pesticides_tonnes": float(pesticides_default),
                    "avg_temp": float(temp_val),
                }
            ]
        )
        raw_pred = float(bundle["pipeline"].predict(row_df)[0])
        predicted_yield = round(max(0.0, raw_pred), 1)
        crop_rmse = float(
            bundle["per_crop_rmse_kg_per_ha"].get(
                canonical_crop, bundle["overall_rmse_kg_per_ha"]
            )
        )
        low_y = round(max(0.0, predicted_yield - crop_rmse), 1)
        high_y = round(predicted_yield + crop_rmse, 1)
        uncertainty_range = {
            "yield_unit": "kg/ha",
            "yield_low": low_y,
            "yield_high": high_y,
            "rmse_margin": round(crop_rmse, 1),
            "harvest_earliest": earliest_date.isoformat(),
            "harvest_latest": latest_date.isoformat(),
        }
        yield_note = (
            f"Yield predicted using {bundle['model_name']} trained on FAO yield_df.csv "
            f"(country context: {matched_area})."
        )
    else:
        uncertainty_range = {
            "yield_unit": "kg/ha",
            "yield_low": None,
            "yield_high": None,
            "rmse_margin": None,
            "harvest_earliest": earliest_date.isoformat(),
            "harvest_latest": latest_date.isoformat(),
        }
        yield_note = (
            f"'{crop_type}' is outside the 10 staple crops in yield_df.csv; "
            "agronomic harvest window is provided without fabricating a yield regression number."
        )

    # 3. Influencing Factors Explanation
    influencing_factors = [
        {
            "factor": "Crop Variety & Maturity Class",
            "detail": f"{canonical_crop} typical maturity window is {min_d}–{max_d} days (baseline {typ_d} days).",
        },
        {
            "factor": "Temperature Regime",
            "detail": f"Average temperature input of {temp_val:.1f}°C adjusted duration by {temp_shift:+d} days.",
        },
        {
            "factor": "Rainfall & Regional Baseline",
            "detail": f"Annual rainfall parameter ({rain_val:.0f} mm/yr) in {matched_area} informs historical yield modeling.",
        },
        {
            "factor": "Irrigation & Soil Context",
            "detail": (
                f"Irrigation: {irrigation_availability or 'Unspecified'}; "
                f"Soil pH: {soil_ph if soil_ph is not None else 'Not recorded'}."
            ),
        },
    ]

    return {
        "canonical_crop": canonical_crop,
        "estimated_harvest_date": estimated_harvest_date,
        "expected_duration_days": adjusted_days,
        "predicted_yield_kg_per_ha": predicted_yield,
        "uncertainty_range": uncertainty_range,
        "influencing_factors": influencing_factors,
        "yield_note": yield_note,
        "model_name": bundle["model_name"],
        "model_version": bundle["model_version"],
    }
