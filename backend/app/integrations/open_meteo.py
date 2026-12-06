from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional
import httpx

from app.core.config import get_settings


@dataclass
class GeocodedLocation:
    latitude: float
    longitude: float
    resolved_name: str


@dataclass
class WeatherObservation:
    temperature_c: float
    humidity_pct: float
    rainfall_mm: float
    wind_speed_kmh: float
    rain_probability_pct: Optional[float]
    raw_payload: dict[str, Any]


def geocode_location(
    location: str, district: Optional[str] = None, state: Optional[str] = None
) -> Optional[GeocodedLocation]:
    """
    Resolve a farm location string to (latitude, longitude) using Open-Meteo Geocoding API.
    Tries specific queries first and falls back to broader city/district names.
    """
    settings = get_settings()
    base_url = settings.OPEN_METEO_GEOCODING_URL.rstrip("/")

    candidates = []
    for q in (location, district, f"{district}, {state}" if district and state else None, state):
        if q and q.strip() and q.strip() not in candidates:
            candidates.append(q.strip())

    with httpx.Client(timeout=8.0) as client:
        for query in candidates:
            try:
                resp = client.get(
                    f"{base_url}/search",
                    params={"name": query, "count": 1, "language": "en", "format": "json"},
                )
                resp.raise_for_status()
                results = resp.json().get("results") or []
                if results:
                    top = results[0]
                    return GeocodedLocation(
                        latitude=float(top["latitude"]),
                        longitude=float(top["longitude"]),
                        resolved_name=top.get("name", query),
                    )
            except httpx.HTTPError:
                continue
    return None


def fetch_open_meteo_weather(latitude: float, longitude: float) -> WeatherObservation:
    """
    Fetch current conditions and hourly/daily forecast from Open-Meteo Forecast API.
    """
    settings = get_settings()
    base_url = settings.OPEN_METEO_BASE_URL.rstrip("/")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,rain,precipitation,wind_speed_10m",
        "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability,precipitation",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max",
        "forecast_days": 7,
        "timezone": "auto",
    }
    with httpx.Client(timeout=10.0) as client:
        resp = client.get(f"{base_url}/forecast", params=params)
        resp.raise_for_status()
        data = resp.json()

    current = data.get("current", {})
    hourly = data.get("hourly", {})
    rain_probs = hourly.get("precipitation_probability") or []
    first_rain_prob = float(rain_probs[0]) if rain_probs else None

    rainfall_val = current.get("precipitation")
    if rainfall_val is None:
        rainfall_val = current.get("rain", 0.0)

    return WeatherObservation(
        temperature_c=float(current.get("temperature_2m", 0.0)),
        humidity_pct=float(current.get("relative_humidity_2m", 0.0)),
        rainfall_mm=float(rainfall_val or 0.0),
        wind_speed_kmh=float(current.get("wind_speed_10m", 0.0)),
        rain_probability_pct=first_rain_prob,
        raw_payload=data,
    )
