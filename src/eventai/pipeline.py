"""Venue + date/time -> collect the 7 factors -> score. A factor without data becomes None."""
import random
import zlib
from datetime import datetime

from . import scoring as sc
from .collectors import accessibility, events, reviews, weather
from .config import GOOGLE_PLACES_API_KEY
from .forecast import predict_value
from .venues import Venue


def _safe(fn, *a, **k):
    try:
        return fn(*a, **k)
    except Exception:  # network/API error, quota, 16-day limit, etc. -> factor is skipped
        return None


def _demo_raw(venue: Venue, when: datetime) -> dict:
    """Offline demo: deterministic fake raw values derived from venue + time."""
    rng = random.Random(zlib.crc32(f"{venue.name}{when.isoformat()}".encode()))
    return {
        "weather": {"temp_c": rng.uniform(2, 34), "precip_mm": rng.choice([0, 0, 0, 0.5, 3]),
                    "wind_kmh": rng.uniform(3, 40)},
        "traffic_speed": rng.uniform(15, 50), "transport_density": rng.uniform(0.1, 0.95),
        "download_mbps": rng.uniform(8, 60), "holiday": rng.random() < 0.1,
        "matches": rng.choice([0, 0, 0, 1, 2]), "rating": rng.uniform(3.2, 4.8),
        "station_m": rng.uniform(100, 2500),
    }


def collect_raw(venue: Venue, when: datetime, forecasters=None, tiles=None) -> dict:
    raw = {"weather": _safe(weather.get_weather, venue.lat, venue.lon, when)}
    holiday = events.is_public_holiday(when.date())
    raw["holiday"] = holiday
    raw["matches"] = _safe(events.football_matches, when.date())
    raw["station_m"] = _safe(accessibility.nearest_station_m, venue.lat, venue.lon)
    raw["rating"] = None
    if venue.place_id and GOOGLE_PLACES_API_KEY:
        r = _safe(reviews.get_rating, venue.place_id)
        raw["rating"] = r and r["rating"]
    raw["download_mbps"] = None
    if tiles is not None:
        from .collectors.connectivity import speed_from_tiles
        raw["download_mbps"] = _safe(speed_from_tiles, tiles, venue.lat, venue.lon)
    raw["traffic_speed"] = raw["transport_density"] = None
    if forecasters:  # optional factors: predict if trained models are available
        raw["traffic_speed"] = _safe(
            predict_value, forecasters["traffic_speed"], when, int(holiday))
        raw["transport_density"] = _safe(
            predict_value, forecasters["transport_density"], when, int(holiday))
    return raw


def evaluate_slot(venue: Venue, when: datetime, offline: bool = False,
                  forecasters=None, tiles=None) -> sc.ScoreResult:
    raw = _demo_raw(venue, when) if offline else collect_raw(venue, when, forecasters, tiles)
    w = raw["weather"]
    f = {
        "weather": w and sc.weather_score(w["temp_c"], w["precip_mm"], w["wind_kmh"]),
        "traffic": None if raw["traffic_speed"] is None else sc.traffic_score(raw["traffic_speed"]),
        "transport_density": None if raw["transport_density"] is None
        else sc.transport_density_score(raw["transport_density"]),
        "connectivity": None if raw["download_mbps"] is None
        else sc.connectivity_score(raw["download_mbps"]),
        "conflicts": None if raw["matches"] is None
        else sc.conflicts_score(raw["holiday"], raw["matches"]),
        "reviews": None if raw["rating"] is None else sc.reviews_score(raw["rating"]),
        "accessibility": None if raw["station_m"] is None
        else sc.accessibility_score(raw["station_m"]),
    }
    return sc.ScoreResult(total=sc.combine(f), factors=f, raw=raw)
