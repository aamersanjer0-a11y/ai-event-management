"""
Open-Meteo Historical Weather API'den 2022-2024 saatlik hava verisini ceker.
Proposal 3 (Literature Review) ile uyumlu: 5 ilce, 2022-2024, saatlik.

Calistirma (repo kokunden):
    pip install -r requirements.txt
    python scripts/fetch_weather.py

Cikti: data/raw/hava_tablosu.csv  (ilce x saat)
Beklenen: 5 ilce x 26.304 saat = 131.520 satir

NOT: ILCELER sozlugu ORNEKTIR. t03'te sectiginiz 5 ilceyle degistirin.
Veri: Open-Meteo (CC BY 4.0, ERA5 reanaliz tabanli) - raporda atif yapin.
"""
import time
from pathlib import Path

import pandas as pd
import requests

ILCELER = {  # ilce: (enlem, boylam)
    "Besiktas": (41.0422, 29.0083),
    "Kadikoy": (40.9910, 29.0270),
    "Sisli": (41.0602, 28.9877),
    "Beyoglu": (41.0370, 28.9770),
    "Sariyer": (41.1670, 29.0570),
}
YILLAR = [2022, 2023, 2024]
URL = "https://archive-api.open-meteo.com/v1/archive"
DEGISKENLER = [
    "temperature_2m", "apparent_temperature", "relative_humidity_2m",
    "precipitation", "rain", "snowfall", "weather_code",
    "cloud_cover", "wind_speed_10m", "wind_gusts_10m",
]
RENAME = {
    "time": "zaman",
    "temperature_2m": "sicaklik_c",
    "apparent_temperature": "hissedilen_c",
    "relative_humidity_2m": "nem_yuzde",
    "precipitation": "yagis_mm",
    "rain": "yagmur_mm",
    "snowfall": "kar_cm",
    "weather_code": "hava_kodu",
    "cloud_cover": "bulut_yuzde",
    "wind_speed_10m": "ruzgar_kmh",
    "wind_gusts_10m": "ruzgar_ani_kmh",
}

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
CACHE = RAW / "weather_cache"


def cek(lat, lon, yil, deneme=5):
    params = {
        "latitude": lat, "longitude": lon,
        "start_date": f"{yil}-01-01", "end_date": f"{yil}-12-31",
        "hourly": ",".join(DEGISKENLER),
        "timezone": "Europe/Istanbul",
    }
    for i in range(deneme):
        r = requests.get(URL, params=params, timeout=60)
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429:
            time.sleep(30 * (i + 1))
            continue
        r.raise_for_status()
    raise RuntimeError(f"Veri alinamadi: {lat},{lon} {yil}")


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    parcalar = []
    for ilce, (lat, lon) in ILCELER.items():
        for yil in YILLAR:
            f = CACHE / f"{ilce}_{yil}.csv"
            if f.exists():  # tekrar calistirinca yeniden indirmez
                parcalar.append(pd.read_csv(f, parse_dates=["zaman"]))
                continue
            print(f"{ilce} {yil} indiriliyor...")
            df = pd.DataFrame(cek(lat, lon, yil)["hourly"]).rename(columns=RENAME)
            df.insert(0, "ilce", ilce)
            df["zaman"] = pd.to_datetime(df["zaman"])
            df.to_csv(f, index=False)
            parcalar.append(df)
            time.sleep(2)

    hava = pd.concat(parcalar, ignore_index=True).sort_values(["ilce", "zaman"])
    beklenen = len(ILCELER) * 26304
    eksik = int(hava.isna().sum().sum())
    print(f"Satir: {len(hava)} (beklenen {beklenen}) | bos hucre: {eksik}")
    hava.to_csv(RAW / "hava_tablosu.csv", index=False)
    print("Kaydedildi: data/raw/hava_tablosu.csv")


if __name__ == "__main__":
    main()
