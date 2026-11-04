"""Venue definition and sample venues (coordinates are approximate; update for your own venues)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Venue:
    name: str
    lat: float
    lon: float
    place_id: str | None = None  # Google Places ID (for reviews/ratings)


PRESETS = [
    Venue("Taksim Square", 41.0370, 28.9850),
    Venue("Istanbul Congress Center (Harbiye)", 41.0467, 28.9893),
    Venue("Maslak (Ayazaga)", 41.1122, 29.0227),
    Venue("Kadikoy Bull Statue", 40.9903, 29.0290),
]
