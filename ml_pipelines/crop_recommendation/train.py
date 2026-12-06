"""
Offline ML Training & Evaluation Pipeline for Module 2: AI Crop Recommendation.

Workflow:
1. Load genuine Crop_recommendation.csv dataset.
2. Perform Exploratory Data Analysis (missing values, class balance, feature bounds).
3. Apply median imputation for missing value resilience + evaluate engineered agronomic ratios.
4. Stratified 80/20 train-test split.
5. Train Decision Tree, Random Forest, and XGBoost classifiers.
6. Evaluate Accuracy, Precision, Recall, F1-score, and Confusion Matrix.
7. Select and persist the best-performing model + authentic evaluation report.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

ROOT_DIR = Path(__file__).resolve().parents[2]
DATASET_PATH = ROOT_DIR / "datasets" / "raw" / "crop_recommendation.csv"
ARTIFACT_DIR = ROOT_DIR / "trained_models" / "crop_recommendation"

FEATURE_COLUMNS = [
    "N",
    "P",
    "K",
    "temperature",
    "humidity",
    "ph",
    "rainfall",
]
TARGET_COLUMN = "label"


def engineer_agronomic_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create domain-inspired nutrient and climate interaction features for comparison."""
    engineered = df[FEATURE_COLUMNS].copy()
    engineered["npk_sum"] = engineered["N"] + engineered["P"] + engineered["K"]
    engineered["n_to_p_ratio"] = engineered["N"] / (engineered["P"] + 1.0)
    engineered["n_to_k_ratio"] = engineered["N"] / (engineered["K"] + 1.0)
    engineered["temp_humidity_index"] = (
        engineered["temperature"] * engineered["humidity"]
    ) / 100.0
    return engineered


def run_training() -> dict:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Crop recommendation dataset not found at {DATASET_PATH}. "
            "Place Crop_recommendation.csv (N,P,K,temperature,humidity,ph,rainfall,label) there."
        )

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATASET_PATH)

    # 1. Exploratory Data Analysis
    missing_counts = {col: int(df[col].isna().sum()) for col in df.columns}
    duplicate_rows = int(df.duplicated().sum())
    class_counts = {
        str(k): int(v) for k, v in df[TARGET_COLUMN].value_counts().sort_index().items()
    }

    feature_bounds = {}
    for col in FEATURE_COLUMNS:
        series = df[col].dropna()
        feature_bounds[col] = {
            "min": round(float(series.min()), 4),
            "max": round(float(series.max()), 4),
            "mean": round(float(series.mean()), 4),
            "std": round(float(series.std()), 4),
        }

    # 2. Missing value handling & target encoding
    X = df[FEATURE_COLUMNS].copy()
    label_encoder = LabelEncoder()
    y = label_encoder.fit_transform(df[TARGET_COLUMN].astype(str))
    class_names = [str(c) for c in label_encoder.classes_]

    # 3. Stratified Train / Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )

    # 4. Feature Engineering Experiment (5-fold CV comparison on training set)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    X_train_eng = engineer_agronomic_features(X_train)
    rf_raw_cv = float(
        cross_val_score(
            RandomForestClassifier(n_estimators=150, random_state=42, n_jobs=-1),
            SimpleImputer(strategy="median").fit_transform(X_train),
            y_train,
            cv=cv,
            scoring="f1_macro",
        ).mean()
    )
    rf_eng_cv = float(
        cross_val_score(
            RandomForestClassifier(n_estimators=150, random_state=42, n_jobs=-1),
            SimpleImputer(strategy="median").fit_transform(X_train_eng),
            y_train,
            cv=cv,
            scoring="f1_macro",
        ).mean()
    )

    # 5. Train & Evaluate Candidate Classifiers on the 7 core features
    # Keeping the 7 core features ensures direct, farmer-readable SHAP explanations.
    candidates = {
        "Decision Tree": DecisionTreeClassifier(random_state=42),
        "Random Forest": RandomForestClassifier(
            n_estimators=200, random_state=42, n_jobs=-1
        ),
        "XGBoost": XGBClassifier(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.08,
            subsample=0.9,
            colsample_bytree=0.9,
            random_state=42,
            eval_metric="mlogloss",
            n_jobs=-1,
        ),
    }

    evaluations = []
    trained_pipelines: dict[str, Pipeline] = {}

    for model_name, clf in candidates.items():
        pipeline = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="median")),
                ("classifier", clf),
            ]
        )
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)

        acc = float(accuracy_score(y_test, y_pred))
        prec_macro = float(precision_score(y_test, y_pred, average="macro", zero_division=0))
        rec_macro = float(recall_score(y_test, y_pred, average="macro", zero_division=0))
        f1_macro = float(f1_score(y_test, y_pred, average="macro", zero_division=0))
        f1_weighted = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))
        cm = confusion_matrix(y_test, y_pred).tolist()

        evaluations.append(
            {
                "model_name": model_name,
                "accuracy": round(acc, 4),
                "precision_macro": round(prec_macro, 4),
                "recall_macro": round(rec_macro, 4),
                "f1_macro": round(f1_macro, 4),
                "f1_weighted": round(f1_weighted, 4),
                "confusion_matrix": cm,
            }
        )
        trained_pipelines[model_name] = pipeline

    # 6. Select Best Model by F1-macro, then Accuracy
    best_eval = max(
        evaluations, key=lambda m: (m["f1_macro"], m["accuracy"])
    )
    best_model_name = best_eval["model_name"]
    best_pipeline = trained_pipelines[best_model_name]
    model_version = f"crop_rec_{best_model_name.lower().replace(' ', '_')}_v1"

    # 7. Save Serialized Model & Authentic Report
    artifact_bundle = {
        "pipeline": best_pipeline,
        "label_encoder": label_encoder,
        "feature_names": FEATURE_COLUMNS,
        "class_names": class_names,
        "model_name": best_model_name,
        "model_version": model_version,
        "feature_bounds": feature_bounds,
    }
    joblib.dump(artifact_bundle, ARTIFACT_DIR / "best_model.joblib")

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "file": "datasets/raw/crop_recommendation.csv",
            "total_rows": int(len(df)),
            "train_rows": int(len(X_train)),
            "test_rows": int(len(X_test)),
            "num_classes": len(class_names),
            "classes": class_names,
            "class_counts": class_counts,
            "missing_values": missing_counts,
            "duplicate_rows": duplicate_rows,
            "feature_bounds": feature_bounds,
        },
        "feature_engineering_experiment": {
            "cv_folds": 5,
            "base_7_features_rf_f1_macro": round(rf_raw_cv, 4),
            "engineered_11_features_rf_f1_macro": round(rf_eng_cv, 4),
            "note": (
                "Base 7 imputed features retained for production inference so SHAP attributions "
                "map directly 1:1 to N, P, K, temperature, humidity, pH, and rainfall."
            ),
        },
        "model_comparisons": evaluations,
        "selected_model": {
            "model_name": best_model_name,
            "model_version": model_version,
            "test_accuracy": best_eval["accuracy"],
            "test_precision_macro": best_eval["precision_macro"],
            "test_recall_macro": best_eval["recall_macro"],
            "test_f1_macro": best_eval["f1_macro"],
            "confusion_matrix": best_eval["confusion_matrix"],
        },
        "dataset_limitations": [
            "Contains 2,200 balanced samples (100 per crop across 22 crops), which are cleaner and more separable than noisy real-world farm measurements.",
            "Does not account for soil texture, irrigation method, pest pressure, market demand, or crop rotation history.",
            "Inputs outside the observed training feature bounds may yield overconfident tree-model probabilities; out-of-range warnings are surfaced during inference.",
            "Predictions serve as decision support and should be validated against local agronomic extension advice.",
        ],
    }

    (ARTIFACT_DIR / "model_report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    return report


if __name__ == "__main__":
    summary = run_training()
    print("Trained Crop Recommendation Models:")
    for m in summary["model_comparisons"]:
        print(
            f"  - {m['model_name']}: Acc={m['accuracy']:.4f}, "
            f"Prec={m['precision_macro']:.4f}, Rec={m['recall_macro']:.4f}, F1={m['f1_macro']:.4f}"
        )
    print("Selected Best Model:", summary["selected_model"]["model_name"])
