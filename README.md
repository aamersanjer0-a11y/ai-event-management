# AI-Based Event Management System

Istinye University – COE401 Capstone Project I.
Mekan + tarih + saat girilir; sistem 7 faktoru degerlendirip 0-100 arasi **uygunluk skoru** uretir ve gerekirse daha iyi saat/mekan onerir.

## 7 Faktor ve veri kaynaklari
| # | Faktor | Kaynak | Modul |
|---|--------|--------|-------|
| 1 | Hava durumu | Open-Meteo (16 gun saatlik tahmin) | `collectors/weather.py` |
| 2 | Trafik hizi | IBB Acik Veri (2022-2024) + ML tahmin | `collectors/ibb.py`, `forecast.py` |
| 3 | Toplu tasima yogunlugu | IBB Acik Veri (2022-2024) + ML tahmin | `collectors/ibb.py`, `forecast.py` |
| 4 | Wi-Fi / 4G hizi | Ookla Open Data | `collectors/connectivity.py` |
| 5 | Cakisan etkinlik / tatil | `holidays` + API-Football | `collectors/events.py` |
| 6 | Mekan yorumlari | Google Places API | `collectors/reviews.py` |
| 7 | Ulasim erisilebilirligi | OpenStreetMap (Overpass) | `collectors/accessibility.py` |

Trafik ve toplu tasima (2, 3) IBB 2024 verisi yetersiz kalirsa **opsiyoneldir**: `None` doner ve skor kalan faktorlerle yeniden normalize edilir.

## ML plani
Random Forest ve XGBoost, "tarihsel ortalama" baseline'i ile karsilastirilir. **Egitim: 2022-2023, test: 2024**, metrik: MAE ve RMSE (`config.py`, `forecast.py`).

## Kurulum
Linux/macOS: `bash scripts/setup.sh` — Windows: `.\scripts\setup.ps1`
(venv olusturur, paketleri kurar, ortami dogrular, testleri calistirir)

Elle:
```bash
make setup && source .venv/bin/activate
make check                  # pandas / scikit-learn / xgboost ... surumleri
cp .env.example .env        # API anahtarlarini gir (Google Places, API-Football)
make evaluate               # model karsilastirma tablosu (simdilik sentetik veri)
make test
make dashboard              # Streamlit arayuzu (Demo modu acik baslar)
```

## Yapilacaklar
1. IBB trafik ve toplu tasima CSV'lerini `data/raw/` altina indir, `load_ibb_csv` ile bagla; `cli.py evaluate` ve dashboard'daki sentetik veriyi degistir.
2. Ookla tile'larini Istanbul icin suzup `data/raw/ookla_istanbul.csv` olarak kaydet.
3. API anahtarlarini `.env` icine yaz; mekanlara Google `place_id` ekle (`venues.py`).
4. Faktor agirliklarini (`config.WEIGHTS`) kalibre et.
5. Dashboard'a harita ve gecmis karsilastirma ekle.

## GitHub'a gonderme
```bash
gh repo create ai-event-management --private --source=. --push
# gh yoksa: github.com'da bos repo ac, sonra
git remote add origin https://github.com/KULLANICI/ai-event-management.git
git push -u origin main
```
Ilk commit'in yazar bilgisini duzelt: `git commit --amend --reset-author --no-edit`
