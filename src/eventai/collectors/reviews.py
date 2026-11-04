"""(6) Mekan yorumlari - Google Places API (New)."""
from ..config import GOOGLE_PLACES_API_KEY, PLACES_URL


def get_rating(place_id: str) -> dict:
    import requests

    r = requests.get(
        f"{PLACES_URL}/{place_id}", timeout=15,
        headers={
            "X-Goog-Api-Key": GOOGLE_PLACES_API_KEY or "",
            "X-Goog-FieldMask": "rating,userRatingCount,reviews",
        },
    )
    r.raise_for_status()
    j = r.json()
    return {"rating": j.get("rating"), "count": j.get("userRatingCount", 0),
            "reviews": j.get("reviews", [])}
