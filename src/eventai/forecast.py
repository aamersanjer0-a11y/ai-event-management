"""Traffic / public transport density forecasting: Random Forest + XGBoost vs. historical average.
Train on 2022-2023, test on 2024; metrics: MAE and RMSE."""
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

from .config import TEST_YEAR, TRAIN_YEARS

FEATURES = ["hour", "dayofweek", "month", "is_weekend", "is_holiday"]


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    dt = pd.to_datetime(d["datetime"])
    d["hour"], d["dayofweek"] = dt.dt.hour, dt.dt.day_of_week
    d["month"], d["year"] = dt.dt.month, dt.dt.year
    d["is_weekend"] = (d["dayofweek"] >= 5).astype(int)
    if "is_holiday" not in d:
        d["is_holiday"] = 0
    return d


def _ml_models(seed: int = 42) -> dict:
    models = {"random_forest": RandomForestRegressor(
        n_estimators=200, min_samples_leaf=3, n_jobs=-1, random_state=seed)}
    try:
        from xgboost import XGBRegressor

        models["xgboost"] = XGBRegressor(
            n_estimators=300, max_depth=5, learning_rate=0.08, random_state=seed, n_jobs=-1)
    except ImportError:
        pass  # if xgboost is not installed, continue with Random Forest only
    return models


def _scores(y, pred) -> dict:
    return {"MAE": float(mean_absolute_error(y, pred)),
            "RMSE": float(np.sqrt(mean_squared_error(y, pred)))}


def evaluate(df: pd.DataFrame, target: str, seed: int = 42):
    """Returns: (results table, fitted ML models, name of the best ML model)."""
    d = add_time_features(df)
    train, test = d[d["year"].isin(TRAIN_YEARS)], d[d["year"] == TEST_YEAR]
    if train.empty or test.empty:
        raise ValueError(f"Data must contain the training years {TRAIN_YEARS} and the test year {TEST_YEAR}.")

    rows, fitted = {}, {}
    base = train.groupby(["dayofweek", "hour"])[target].mean()
    base_pred = base.reindex(pd.MultiIndex.from_frame(test[["dayofweek", "hour"]])).to_numpy()
    rows["historical_average"] = _scores(test[target], base_pred)

    for name, m in _ml_models(seed).items():
        m.fit(train[FEATURES], train[target])
        fitted[name] = m
        rows[name] = _scores(test[target], m.predict(test[FEATURES]))

    table = pd.DataFrame(rows).T.sort_values("RMSE")
    best = min(fitted, key=lambda k: rows[k]["RMSE"])
    return table, fitted, best


def predict_value(model, when, is_holiday: int = 0) -> float:
    row = pd.DataFrame([{"datetime": when, "is_holiday": is_holiday}])
    return float(model.predict(add_time_features(row)[FEATURES])[0])


def train_forecasters(df: pd.DataFrame, targets=("traffic_speed", "transport_density")) -> dict:
    """Returns the best ML model for each target: {target: model}."""
    out = {}
    for t in targets:
        _, fitted, best = evaluate(df, t)
        out[t] = fitted[best]
    return out


def save(models, path: str = "models/forecasters.joblib"):
    joblib.dump(models, path)


def load(path: str = "models/forecasters.joblib"):
    return joblib.load(path)
