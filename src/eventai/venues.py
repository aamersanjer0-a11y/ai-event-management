"""Venue definition and sample venues (coordinates are approximate; update for your own venues)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Venue:
    name: str
    lat: float
    lon: float
    place_id: str | None = None  # Google Places ID (for reviews/ratings)

PRESETS = [
    # Kadikoy
    Venue("Sureyya Opera House (Kadikoy)", 40.9886, 29.0277),
    Venue("Caddebostan Cultural Center (Kadikoy)", 40.9675, 29.0633),
    Venue("Muze Gazhane (Kadikoy)", 40.9957, 29.0430),

    # Besiktas
    Venue("Zorlu Performing Arts Center (Besiktas)", 41.0669, 29.0174),
    Venue("Besiktas Cultural Center (Besiktas)", 41.0432, 29.0065),
    Venue("Yildiz Park (Besiktas)", 41.0506, 29.0142),

    # Sisli
    Venue("Cemal Resit Rey Concert Hall (Sisli)", 41.0471, 28.9886),
    Venue("Istanbul Congress Center (Sisli)", 41.0467, 28.9893),
    Venue("Harbiye Open Air Theatre (Sisli)", 41.0478, 28.9916),

    # Beyoglu
    Venue("Ataturk Cultural Center (Beyoglu)", 41.0367, 28.9874),
    Venue("Halic Congress Center (Beyoglu)", 41.0545, 28.9488),
    Venue("Salon IKSV (Beyoglu)", 41.0294, 28.9743),

    # Sariyer
    Venue("Volkswagen Arena (Sariyer)", 41.1095, 29.0218),
    Venue("Sakip Sabanci Museum (Sariyer)", 41.1056, 29.0567),
    Venue("The Grand Tarabya (Sariyer)", 41.1385, 29.0562),

]
