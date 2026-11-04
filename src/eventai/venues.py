
"""Sample Istanbul event venues.

Coordinates are reference points for prototype use.
Some venues still require precise map verification.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Venue:
    name: str
    lat: float
    lon: float
    place_id: str | None = None  # Google Places ID


PRESETS = [
    # Kadikoy
    Venue("Sureyya Opera House (Kadikoy)", 40.98805, 29.02864),
    Venue("Caddebostan Cultural Center (Kadikoy)", 40.9674717, 29.0646324),
    Venue("Muze Gazhane (Kadikoy)", 40.99673, 29.04291),

    # Besiktas
    Venue("Zorlu Performing Arts Center (Besiktas)", 41.0669, 29.0174),
    Venue("Besiktas Cultural Center (Besiktas)", 41.0432, 29.0065),  # Approximate
    Venue("Yildiz Park (Besiktas)", 41.04687, 29.01749),

    # Sisli
    Venue("Cemal Resit Rey Concert Hall (Sisli)", 41.04818, 28.99015),
    Venue("Istanbul Congress Center (Sisli)", 41.04624, 28.98930),
    Venue("Harbiye Open Air Theatre (Sisli)", 41.04613, 28.99005),

    # Beyoglu
    Venue("Ataturk Cultural Center (Beyoglu)", 41.03657, 28.98825),
    Venue("Halic Congress Center (Beyoglu)", 41.050277, 28.940071),
    Venue("Salon IKSV (Beyoglu)", 41.0294, 28.9743),  # Approximate

    # Sariyer
    Venue("Volkswagen Arena (Sariyer)", 41.10873, 29.00768),
    Venue("Sakip Sabanci Museum (Sariyer)", 41.10602, 29.05563),
    Venue("The Grand Tarabya (Sariyer)", 41.13927, 29.05572),
]
