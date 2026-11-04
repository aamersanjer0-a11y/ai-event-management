# AI-Based Event Management System

Istinye University – Department of Computer Engineering – COE401 Capstone Project I.

The user enters a venue, a date and a time. The system evaluates seven factors for that time slot, produces a **suitability score (0-100)** and, if needed, recommends a better time or venue.

## The 7 factors and data sources
| # | Factor | Source | Module |
|---|--------|--------|--------|
| 1 | Weather | Open-Meteo (hourly forecast, up to 16 days) | `collectors/weather.py` |
| 2 | Traffic speed | IBB Open Data (2022-2024) + ML forecast | `collectors/ibb.py`, `forecast.py` |
| 3 | Public transport density | IBB Open Data (2022-2024) + ML forecast | `collectors/ibb.py`, `forecast.py` |
| 4 | Wi-Fi / 4G speed | Ookla Open Data | `collectors/connectivity.py` |
| 5 | Conflicting events / holidays | `holidays` library + API-Football | `collectors/events.py` |
| 6 | Venue reviews | Google Places API | `collectors/reviews.py` |
| 7 | Transport accessibility | OpenStreetMap (Overpass) | `collectors/accessibility.py` |

Traffic and public transport (2, 3) are **optional**: if the IBB data for 2024 is not sufficient, the factor returns `None` and the score is re-normalized over the remaining factors.

## ML plan
Random Forest and XGBoost are compared against a "historical average" baseline. **Train: 2022-2023, test: 2024**, metrics: MAE and RMSE (`config.py`, `forecast.py`).

## Setup
Windows (PowerShell):
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\setup.ps1
```
Linux / macOS: `bash scripts/setup.sh`

The script creates a virtual environment, installs the dependencies, verifies the environment and runs the tests.

Useful commands (inside the activated environment):
```bash
python scripts/check_env.py                  # verify pandas / scikit-learn / xgboost ...
python -m eventai.cli evaluate               # model comparison table (synthetic data for now)
python -m eventai.cli score --offline        # sample score
pytest                                       # tests
streamlit run src/eventai/dashboard/app.py   # dashboard (demo mode on by default)
```
Copy `.env.example` to `.env` and fill in the API keys (Google Places, API-Football).

## Project structure
```
src/eventai/   collectors/, forecast.py, scoring.py, pipeline.py, recommend.py, dashboard/
tests/         unit tests
data/          raw/ and processed/ (not tracked by git)
models/        trained models (not tracked by git)
scripts/       setup and environment check
```

## Roadmap
1. Download the IBB traffic and public transport CSVs into `data/raw/`, connect them with `load_ibb_csv`, and replace the synthetic data in `cli.py` and the dashboard.
2. Filter the Ookla tiles for Istanbul and save them as `data/raw/ookla_istanbul.csv`.
3. Put the API keys in `.env`; add Google `place_id` values to the venues in `venues.py`.
4. Calibrate the factor weights in `config.WEIGHTS`.
5. Add a map and historical comparison to the dashboard.

## Team
Parvana Babakarkhil, Aamer Mashar Sanjer
