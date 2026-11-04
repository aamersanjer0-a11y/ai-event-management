"""(5) Cakisan etkinlikler ve resmi tatiller - holidays kutuphanesi + API-Football."""
from datetime import date

from ..config import API_FOOTBALL_KEY, API_FOOTBALL_URL, TZ

_FIXED = {(1, 1), (4, 23), (5, 1), (5, 19), (7, 15), (8, 30), (10, 29)}


def is_public_holiday(d: date) -> bool:
    try:
        import holidays

        return d in holidays.country_holidays("TR")
    except ImportError:  # kutuphane yoksa sabit tarihli resmi tatiller
        return (d.month, d.day) in _FIXED


def football_matches(d: date, city: str = "stanbul") -> int:
    """O gun Istanbul'da oynanan mac sayisi (API-Football)."""
    import requests

    r = requests.get(
        API_FOOTBALL_URL, timeout=15,
        headers={"x-apisports-key": API_FOOTBALL_KEY or ""},
        params={"date": d.isoformat(), "timezone": TZ},
    )
    r.raise_for_status()
    fixtures = r.json().get("response", [])
    return sum(1 for f in fixtures if city in (f["fixture"]["venue"].get("city") or "").lower())
