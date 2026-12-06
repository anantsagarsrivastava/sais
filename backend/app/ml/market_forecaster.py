"""
Time-series forecasting helper for Crop Market Intelligence.

Only generates forecasts when sufficient historical data points (>= 7 distinct dates)
exist, and strictly tags every point as `historical` or `forecast` so predicted
values are never confused with observed market records.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any
import numpy as np
from sklearn.linear_model import Ridge

MIN_HISTORY_POINTS_FOR_FORECAST = 7


def generate_price_forecast(
    observations: list[tuple[date, float]],
    horizon_days: int = 7,
) -> dict[str, Any]:
    """
    Fit a regularized linear trend + day-index Ridge regression over chronologically
    aggregated historical modal prices when sufficient observations exist.
    """
    if not observations:
        return {
            "forecast_available": False,
            "reason": "No historical price records available for the selected filters.",
            "historical": [],
            "forecast": [],
            "model_note": None,
        }

    # Aggregate duplicate dates (e.g., multiple markets on same date) by daily mean
    by_date: dict[date, list[float]] = {}
    for d, price in observations:
        by_date.setdefault(d, []).append(float(price))

    sorted_dates = sorted(by_date.keys())
    daily_series = [
        (d, round(sum(by_date[d]) / len(by_date[d]), 2)) for d in sorted_dates
    ]

    historical_points = [
        {"date": d.isoformat(), "modal_price": val, "series_type": "historical"}
        for d, val in daily_series
    ]

    if len(daily_series) < MIN_HISTORY_POINTS_FOR_FORECAST:
        return {
            "forecast_available": False,
            "reason": (
                f"At least {MIN_HISTORY_POINTS_FOR_FORECAST} distinct historical dates are required "
                f"for time-series forecasting (found {len(daily_series)})."
            ),
            "historical": historical_points,
            "forecast": [],
            "model_note": None,
        }

    base_date = daily_series[0][0]
    X = np.array([[(d - base_date).days] for d, _ in daily_series], dtype=float)
    y = np.array([val for _, val in daily_series], dtype=float)

    model = Ridge(alpha=1.0)
    model.fit(X, y)
    preds_hist = model.predict(X)
    residual_std = float(np.std(y - preds_hist)) if len(y) > 2 else 0.0

    last_date = daily_series[-1][0]
    forecast_points = []
    for step in range(1, horizon_days + 1):
        target_date = last_date + timedelta(days=step)
        day_offset = float((target_date - base_date).days)
        pred_val = max(0.0, float(model.predict(np.array([[day_offset]]))[0]))
        margin = round(1.28 * residual_std, 2)  # ~80% residual interval
        forecast_points.append(
            {
                "date": target_date.isoformat(),
                "modal_price": round(pred_val, 2),
                "lower_bound": round(max(0.0, pred_val - margin), 2),
                "upper_bound": round(pred_val + margin, 2),
                "series_type": "forecast",
            }
        )

    return {
        "forecast_available": True,
        "reason": None,
        "historical": historical_points,
        "forecast": forecast_points,
        "model_note": (
            f"Ridge time-trend baseline fit on {len(daily_series)} observed dates "
            "(forecasts are statistical extrapolations, not guaranteed mandi prices)."
        ),
    }
