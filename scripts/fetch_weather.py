"""
Download hourly historical weather (2022-2024) from the Open-Meteo Archive API.

One time series per district (the same 5 districts used in venues.py).
Run from the repository root:
    python scripts/fetch_weather.py

Output: data/raw/weather_hourly.csv
Expected: 5 districts x 26,304 hours = 131,520 rows

Data: Open-Meteo (CC BY 4.0, ERA5 reanalysis based, ~10 km grid).
Cite Open-Meteo in the report.
"""
import time
from pathlib import Path

import pandas as pd
import requests

# district: (latitude, longitude) - approximate district centers
DISTRICTS = {
    "Besiktas": (41.0422, 29.0083),
    "Kadikoy": (40.9910, 29.0270),
    "Sisli": (41.0602, 28.9877),
    "Beyoglu": (41.0370, 28.9770),
    "Sariyer": (41.1670, 29.0570),
}
YEARS = [2022, 2023, 2024]
URL = "https://archive-api.open-meteo.com/v1/archive"
VARIABLES = [
    "temperature_2m", "apparent_temperature", "relative_humidity_2m",
    "precipitation", "rain", "snowfall", "weather_code",
    "cloud_cover", "wind_speed_10m", "wind_gusts_10m",
]
RENAME = {
    "time": "datetime",
    "temperature_2m": "temperature_c",
    "apparent_temperature": "apparent_temperature_c",
    "relative_humidity_2m": "humidity_pct",
    "precipitation": "precipitation_mm",
    "rain": "rain_mm",
    "snowfall": "snowfall_cm",
    "weather_code": "weather_code",
    "cloud_cover": "cloud_cover_pct",
    "wind_speed_10m": "wind_speed_kmh",
    "wind_gusts_10m": "wind_gust_kmh",
}

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
CACHE = RAW / "weather_cache"


def fetch(lat, lon, year, retries=5):
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": f"{year}-01-01",
        "end_date": f"{year}-12-31",
        "hourly": ",".join(VARIABLES),
        "timezone": "Europe/Istanbul",
    }
    for i in range(retries):
        r = requests.get(URL, params=params, timeout=60)
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429:  # rate limit: wait and retry
            time.sleep(30 * (i + 1))
            continue
        r.raise_for_status()
    raise RuntimeError(f"Download failed: {lat},{lon} {year}")


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    parts = []
    for district, (lat, lon) in DISTRICTS.items():
        for year in YEARS:
            f = CACHE / f"{district}_{year}.csv"
            if f.exists():  # skip already downloaded files on re-run
                parts.append(pd.read_csv(f, parse_dates=["datetime"]))
                continue
            print(f"Downloading {district} {year}...")
            df = pd.DataFrame(fetch(lat, lon, year)["hourly"]).rename(columns=RENAME)
            df.insert(0, "district", district)
            df["datetime"] = pd.to_datetime(df["datetime"])
            df.to_csv(f, index=False)
            parts.append(df)
            time.sleep(2)  # be polite to the API

    weather = pd.concat(parts, ignore_index=True).sort_values(["district", "datetime"])
    expected = len(DISTRICTS) * 26304
    missing = int(weather.isna().sum().sum())
    print(f"Rows: {len(weather)} (expected {expected}) | missing cells: {missing}")
    weather.to_csv(RAW / "weather_hourly.csv", index=False)
    print("Saved: data/raw/weather_hourly.csv")


if __name__ == "__main__":
    main()
