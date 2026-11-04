"""Merkezi ayarlar: faktor agirliklari, API adresleri, egitim/test yillari."""
import os

TZ = "Europe/Istanbul"

# 7 faktorun toplam puandaki agirliklari (normalize edilir)
WEIGHTS = {
    "weather": 0.20,
    "traffic": 0.15,
    "transport_density": 0.10,
    "connectivity": 0.10,
    "conflicts": 0.15,
    "reviews": 0.10,
    "accessibility": 0.20,
}
# IBB 2024 verisi yeni yayinlanmazsa bu iki faktor opsiyonel kalir (None -> hesaba katilmaz)
OPTIONAL_FACTORS = {"traffic", "transport_density"}

TRAIN_YEARS = (2022, 2023)
TEST_YEAR = 2024

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
API_FOOTBALL_URL = "https://v3.football.api-sports.io/fixtures"
PLACES_URL = "https://places.googleapis.com/v1/places"

GOOGLE_PLACES_API_KEY = os.getenv("GOOGLE_PLACES_API_KEY")
API_FOOTBALL_KEY = os.getenv("API_FOOTBALL_KEY")
