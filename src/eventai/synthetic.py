"""Synthetic hourly data (2022-2024) for development until the real IBB data is available."""
import numpy as np
import pandas as pd

HOLIDAYS = {(1, 1), (4, 23), (5, 1), (5, 19), (7, 15), (8, 30), (10, 29)}


def make_hourly(start="2022-01-01", end="2024-12-31 23:00", seed=42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dt = pd.date_range(start, end, freq="h")
    df = pd.DataFrame({"datetime": dt})
    h, dow = dt.hour.to_numpy(), dt.day_of_week.to_numpy()
    df["is_holiday"] = [int((t.month, t.day) in HOLIDAYS) for t in dt]
    off = ((dow >= 5) | (df["is_holiday"].to_numpy() == 1)).astype(float)
    rush = np.exp(-((h - 8) ** 2) / 4) + np.exp(-((h - 18) ** 2) / 5)  # morning/evening rush hours
    load = rush * (1 - 0.6 * off) + 0.25 * (h >= 11) * (h <= 20) * off
    df["traffic_speed"] = np.clip(52 - 32 * load + rng.normal(0, 2.5, len(df)), 8, 60)
    df["transport_density"] = np.clip(0.15 + 0.75 * load + rng.normal(0, 0.05, len(df)), 0, 1)
    return df
