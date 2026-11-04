"""(2)(3) Trafik ve toplu tasima - IBB Acik Veri Portali saatlik CSV'leri.

CSV'leri portaldan indirip data/raw/ altina koy, sonra sutun adlarini eslestir:
    df = load_ibb_csv("data/raw/trafik_2024.csv", "DATE_TIME", "AVERAGE_SPEED", "traffic_speed")
"""
import pandas as pd


def load_ibb_csv(path: str, datetime_col: str, value_col: str, target: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    out = pd.DataFrame({
        "datetime": pd.to_datetime(df[datetime_col]),
        target: pd.to_numeric(df[value_col], errors="coerce"),
    }).dropna()
    # ayni saate ait birden fazla satir varsa (ilce/hat) saatlik ortalama al
    return out.groupby("datetime", as_index=False)[target].mean()
