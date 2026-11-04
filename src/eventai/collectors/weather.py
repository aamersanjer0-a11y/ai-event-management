"""(1) Weather - Open-Meteo (hourly, up to 16 days ahead)."""
from datetime import datetime
from functools import lru_cache

from ..config import OPEN_METEO_URL, TZ


@lru_cache(maxsize=32)
def _fetch(lat: float, lon: float) -> dict:
    import requests

    r = requests.get(OPEN_METEO_URL, timeout=15, params={
        "latitude": lat, "longitude": lon, "timezone": TZ, "forecast_days": 16,
        "hourly": "temperature_2m,precipitation,wind_speed_10m",
    })
    r.raise_for_status()
    return r.json()["hourly"]


def get_weather(lat: float, lon: float, when: datetime) -> dict:
    """Temperature (C), precipitation (mm) and wind (km/h) for the given hour. Raises ValueError beyond 16 days."""
    h = _fetch(round(lat, 3), round(lon, 3))
    i = h["time"].index(when.strftime("%Y-%m-%dT%H:00"))
    return {
        "temp_c": h["temperature_2m"][i],
        "precip_mm": h["precipitation"][i],
        "wind_kmh": h["wind_speed_10m"][i],
    }
