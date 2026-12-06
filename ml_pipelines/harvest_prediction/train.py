"""
Offline ML Training & Evaluation Pipeline for Module 7: Harvest & Yield Prediction.

Trains Linear Regression, Random Forest Regressor, and XGBoost Regressor on the
genuine 28,242-row FAO/World Bank agricultural yield dataset (`yield_df.csv`),
evaluates MAE, RMSE, and R^2 Score on a held-out 20% test split, and saves the
best model + authentic evaluation report.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBRegressor

ROOT_DIR = Path(__file__).resolve().parents[2]
DATASET_PATH = ROOT_DIR / "datasets" / "raw" / "yield_df.csv"
ARTIFACT_DIR = ROOT_DIR / "trained_models" / "harvest_prediction"

CATEGORICAL_COLS = ["Area", "Item"]
NUMERIC_COLS = ["average_rain_fall_mm_per_year", "pesticides_tonnes", "avg_temp"]
ALL_FEATURES = CATEGORICAL_COLS + NUMERIC_COLS


def run_training() -> dict:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Harvest yield dataset not found at {DATASET_PATH}."
        )

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATASET_PATH)

    # Convert FAO hg/ha_yield -> kg/ha (1 hg/ha = 0.1 kg/ha)
    df = df.dropna(subset=ALL_FEATURES + ["hg/ha_yield"]).copy()
    df["yield_kg_per_ha"] = df["hg/ha_yield"].astype(float) * 0.1

    X = df[ALL_FEATURES]
    y = df["yield_kg_per_ha"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                CATEGORICAL_COLS,
            ),
            (
                "num",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                NUMERIC_COLS,
            ),
        ]
    )

    candidates = {
        "Linear Regression": LinearRegression(),
        "Random Forest Regressor": RandomForestRegressor(
            n_estimators=120, max_depth=24, random_state=42, n_jobs=-1
        ),
        "XGBoost Regressor": XGBRegressor(
            n_estimators=220,
            max_depth=7,
            learning_rate=0.08,
            subsample=0.9,
            colsample_bytree=0.9,
            random_state=42,
            n_jobs=-1,
        ),
    }

    evaluations = []
    trained_pipelines: dict[str, Pipeline] = {}
    test_predictions: dict[str, np.ndarray] = {}

    for model_name, reg in candidates.items():
        pipe = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                ("regressor", reg),
            ]
        )
        pipe.fit(X_train, y_train)
        preds = np.clip(pipe.predict(X_test), 0.0, None)

        mae = float(mean_absolute_error(y_test, preds))
        rmse = float(root_mean_squared_error(y_test, preds))
        r2 = float(r2_score(y_test, preds))

        evaluations.append(
            {
                "model_name": model_name,
                "mae_kg_per_ha": round(mae, 2),
                "rmse_kg_per_ha": round(rmse, 2),
                "r2_score": round(r2, 4),
            }
        )
        trained_pipelines[model_name] = pipe
        test_predictions[model_name] = preds

    best_eval = max(evaluations, key=lambda m: (m["r2_score"], -m["rmse_kg_per_ha"]))
    best_name = best_eval["model_name"]
    best_pipeline = trained_pipelines[best_name]
    best_preds = test_predictions[best_name]
    model_version = f"harvest_{best_name.lower().replace(' ', '_')}_v1"

    # Compute per-crop residual RMSE on test split for realistic uncertainty ranges
    eval_df = pd.DataFrame(
        {
            "Item": X_test["Item"].values,
            "residual": y_test.values - best_preds,
        }
    )
    per_crop_rmse = {}
    for item_name, grp in eval_df.groupby("Item"):
        per_crop_rmse[str(item_name)] = round(
            float(np.sqrt(np.mean(grp["residual"].values ** 2))), 2
        )

    median_pesticides_by_area = (
        df.groupby("Area")["pesticides_tonnes"].median().to_dict()
    )
    global_median_pesticides = float(df["pesticides_tonnes"].median())

    countries = sorted(df["Area"].unique().tolist())
    crops = sorted(df["Item"].unique().tolist())

    bundle = {
        "pipeline": best_pipeline,
        "model_name": best_name,
        "model_version": model_version,
        "feature_columns": ALL_FEATURES,
        "countries": countries,
        "crops": crops,
        "overall_rmse_kg_per_ha": best_eval["rmse_kg_per_ha"],
        "per_crop_rmse_kg_per_ha": per_crop_rmse,
        "median_pesticides_by_area": {
            str(k): float(v) for k, v in median_pesticides_by_area.items()
        },
        "global_median_pesticides": global_median_pesticides,
    }
    joblib.dump(bundle, ARTIFACT_DIR / "best_model.joblib")

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "file": "datasets/raw/yield_df.csv",
            "total_rows": int(len(df)),
            "train_rows": int(len(X_train)),
            "test_rows": int(len(X_test)),
            "num_countries": len(countries),
            "crops": crops,
            "year_range": [int(df["Year"].min()), int(df["Year"].max())],
            "target_unit": "kg/ha (converted from FAO hg/ha)",
        },
        "model_comparisons": evaluations,
        "selected_model": {
            "model_name": best_name,
            "model_version": model_version,
            "mae_kg_per_ha": best_eval["mae_kg_per_ha"],
            "rmse_kg_per_ha": best_eval["rmse_kg_per_ha"],
            "r2_score": best_eval["r2_score"],
            "per_crop_rmse_kg_per_ha": per_crop_rmse,
        },
        "dataset_limitations": [
            "FAO/World Bank yield_df.csv captures country-level historical annual yields (1990–2013) across 10 major crops rather than parcel-level soil NPK trials.",
            "Crops outside the 10 trained FAO classes receive an agronomic harvest-window estimate only, with yield prediction transparently omitted.",
            "Estimated harvest dates and crop durations are computed from documented agronomic maturity ranges adjusted for temperature and irrigation, because yield_df.csv does not contain sowing-to-harvest day counts.",
            "Yield estimates carry +/- RMSE uncertainty intervals and should be used as planning guidance rather than guaranteed output.",
        ],
    }

    (ARTIFACT_DIR / "model_report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    return report


if __name__ == "__main__":
    summary = run_training()
    print("Trained Harvest Yield Regressors:")
    for m in summary["model_comparisons"]:
        print(
            f"  - {m['model_name']}: MAE={m['mae_kg_per_ha']} kg/ha, "
            f"RMSE={m['rmse_kg_per_ha']} kg/ha, R2={m['r2_score']}"
        )
    print("Selected Best Model:", summary["selected_model"]["model_name"])
