"""Mekan tanimi ve ornek mekanlar (koordinatlar yaklasiktir, kendi mekanin icin guncelle)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Venue:
    name: str
    lat: float
    lon: float
    place_id: str | None = None  # Google Places ID (yorum/puan icin)


PRESETS = [
    Venue("Taksim Meydani", 41.0370, 28.9850),
    Venue("Istanbul Kongre Merkezi (Harbiye)", 41.0467, 28.9893),
    Venue("Maslak (Ayazaga)", 41.1122, 29.0227),
    Venue("Kadikoy Boga Heykeli", 40.9903, 29.0290),
]
