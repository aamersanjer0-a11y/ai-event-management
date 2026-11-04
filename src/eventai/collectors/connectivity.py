"""(4) Wi-Fi / 4G speed - Ookla Open Data.

Filter the Ookla tile file for Istanbul and save a CSV with tile centers:
columns: lat, lon, avg_d_kbps  ->  data/raw/ookla_istanbul.csv
"""
import numpy as np
import pandas as pd

from .accessibility import haversine_m


def load_tiles(path: str = "data/raw/ookla_istanbul.csv") -> pd.DataFrame:
    return pd.read_csv(path)


def speed_from_tiles(tiles: pd.DataFrame, lat: float, lon: float, radius_m: float = 1000):
    """Mean download speed (Mbps) of tiles within the radius; None if there are none."""
    d = haversine_m(lat, lon, tiles["lat"].to_numpy(), tiles["lon"].to_numpy())
    near = tiles[np.asarray(d) <= radius_m]
    return None if near.empty else float(near["avg_d_kbps"].mean() / 1000)
