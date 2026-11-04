"""(2)(3) Traffic and public transport - hourly CSVs from the IBB Open Data Portal.

Download the CSVs from the portal into data/raw/, then map the column names:
    df = load_ibb_csv("data/raw/trafik_2024.csv", "DATE_TIME", "AVERAGE_SPEED", "traffic_speed")
"""
import pandas as pd


def load_ibb_csv(path: str, datetime_col: str, value_col: str, target: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    out = pd.DataFrame({
        "datetime": pd.to_datetime(df[datetime_col]),
        target: pd.to_numeric(df[value_col], errors="coerce"),
    }).dropna()
    # if several rows share the same hour (district/line), take the hourly mean
    return out.groupby("datetime", as_index=False)[target].mean()
