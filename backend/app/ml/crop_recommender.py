from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import shap

from app.core.config import ROOT_DIR

ARTIFACT_DIR = ROOT_DIR / "trained_models" / "crop_recommendation"
MODEL_PATH = ARTIFACT_DIR / "best_model.joblib"
REPORT_PATH = ARTIFACT_DIR / "model_report.json"

FEATURE_DISPLAY_NAMES = {
    "N": "Nitrogen (N)",
    "P": "Phosphorus (P)",
    "K": "Potassium (K)",
    "temperature": "Temperature (°C)",
    "humidity": "Humidity (%)",
    "ph": "Soil pH",
    "rainfall": "Rainfall (mm)",
}


class CropModelNotFoundError(RuntimeError):
    """Raised when the trained crop recommendation artifact is missing."""


@lru_cache(maxsize=1)
def _load_bundle() -> dict[str, Any]:
    if not MODEL_PATH.exists():
        raise CropModelNotFoundError(
            "Trained crop recommendation model not found. "
            "Run `python ml_pipelines/crop_recommendation/train.py` first."
        )
    return joblib.load(MODEL_PATH)


@lru_cache(maxsize=1)
def get_model_report() -> dict[str, Any]:
    if not REPORT_PATH.exists():
        raise CropModelNotFoundError(
            "Model evaluation report not found. "
            "Run `python ml_pipelines/crop_recommendation/train.py` first."
        )
    return json.loads(REPORT_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _get_tree_explainer() -> shap.TreeExplainer:
    bundle = _load_bundle()
    classifier = bundle["pipeline"].named_steps["classifier"]
    return shap.TreeExplainer(classifier)


def _extract_class_shap_vector(
    shap_values: Any, class_idx: int, n_features: int
) -> list[float]:
    """Normalize SHAP TreeExplainer outputs across sklearn/xgboost/shap versions."""
    if isinstance(shap_values, list):
        arr = np.asarray(shap_values[class_idx])
        return [float(x) for x in arr[0][:n_features]]

    arr = np.asarray(shap_values)
    if arr.ndim == 3:
        # Shape (n_samples, n_features, n_classes)
        return [float(x) for x in arr[0, :n_features, class_idx]]
    if arr.ndim == 2:
        return [float(x) for x in arr[0, :n_features]]
    return [0.0] * n_features


def predict_crop(features: dict[str, float]) -> dict[str, Any]:
    """
    Predict suitable crops, class probabilities, out-of-range warnings,
    and SHAP feature attributions for the top predicted crop.
    """
    bundle = _load_bundle()
    pipeline = bundle["pipeline"]
    feature_names: list[str] = bundle["feature_names"]
    class_names: list[str] = bundle["class_names"]
    feature_bounds: dict[str, dict[str, float]] = bundle.get("feature_bounds", {})

    row_df = pd.DataFrame([{col: float(features[col]) for col in feature_names}])
    probs = pipeline.predict_proba(row_df)[0]

    ranked_indices = np.argsort(probs)[::-1]
    top_idx = int(ranked_indices[0])
    recommended_crop = str(class_names[top_idx])
    confidence = float(probs[top_idx])

    alternatives = [
        {
            "crop": str(class_names[int(idx)]),
            "probability": round(float(probs[int(idx)]), 4),
        }
        for idx in ranked_indices[:5]
    ]

    # SHAP explanation on imputed input vector
    imputer = pipeline.named_steps["imputer"]
    X_imputed = imputer.transform(row_df)
    explainer = _get_tree_explainer()
    raw_shap = explainer.shap_values(X_imputed)
    shap_vec = _extract_class_shap_vector(raw_shap, top_idx, len(feature_names))

    shap_explanation = []
    for col, s_val in zip(feature_names, shap_vec):
        shap_explanation.append(
            {
                "feature": col,
                "display_name": FEATURE_DISPLAY_NAMES.get(col, col),
                "value": round(float(features[col]), 2),
                "shap_value": round(float(s_val), 4),
                "impact": "positive" if s_val >= 0 else "negative",
            }
        )
    shap_explanation.sort(key=lambda item: abs(item["shap_value"]), reverse=True)

    # Check whether inputs fall outside observed training dataset bounds
    out_of_range_warnings = []
    for col in feature_names:
        bounds = feature_bounds.get(col)
        if not bounds:
            continue
        val = float(features[col])
        if val < bounds["min"] or val > bounds["max"]:
            out_of_range_warnings.append(
                f"{FEATURE_DISPLAY_NAMES.get(col, col)} ({val:.1f}) is outside training range "
                f"[{bounds['min']:.1f}, {bounds['max']:.1f}]."
            )

    return {
        "recommended_crop": recommended_crop,
        "confidence": round(confidence, 4),
        "alternatives": alternatives,
        "shap_explanation": shap_explanation,
        "model_name": bundle["model_name"],
        "model_version": bundle["model_version"],
        "out_of_range_warnings": out_of_range_warnings,
    }
