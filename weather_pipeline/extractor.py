"""Fetch live current weather observations from Open-Meteo."""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

import requests

LOGGER = logging.getLogger(__name__)
API_URL = "https://api.open-meteo.com/v1/forecast"
# Approximate city-centre coordinates; Open-Meteo does not require an API key.
CITIES: dict[str, tuple[float, float]] = {
    "Surat": (21.1702, 72.8311),
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.6139, 77.2090),
    "Ahmedabad": (23.0225, 72.5714),
    "Bangalore": (12.9716, 77.5946),
}


def fetch_current_weather(
    session: Any = requests,
    timeout: int = 15,
) -> list[dict[str, Any]]:
    """Return one live observation per configured city, skipping failed cities."""
    observations: list[dict[str, Any]] = []
    for city, (latitude, longitude) in CITIES.items():
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
            "timezone": "UTC",
        }
        try:
            response = session.get(API_URL, params=params, timeout=timeout)
            response.raise_for_status()
            payload = response.json()
            current = payload["current"]
            observations.append(
                {
                    "city": city,
                    "observed_at": current["time"],
                    "temperature_c": current["temperature_2m"],
                    "humidity_pct": current["relative_humidity_2m"],
                    "wind_speed_kmh": current["wind_speed_10m"],
                }
            )
        except (requests.RequestException, KeyError, TypeError, ValueError) as exc:
            LOGGER.exception("Could not fetch current weather for %s: %s", city, exc)
        except Exception as exc:  # Defensive boundary for unexpected API/client errors.
            LOGGER.exception("Unexpected error fetching %s: %s", city, exc)
    return observations
