"""(7) Transport accessibility - nearest metro/bus stop via OpenStreetMap (Overpass)."""
import numpy as np

from ..config import OVERPASS_URL


def haversine_m(lat1, lon1, lat2, lon2):
    """Distance between two coordinates in meters. Accepts scalars or numpy arrays."""
    r = 6371000.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi, dl = p2 - p1, np.radians(lon2) - np.radians(lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))


def nearest_station_m(lat: float, lon: float, radius_m: int = 2000):
    """Distance (m) to the nearest station/stop; None if none within the radius."""
    import requests

    q = (f'[out:json][timeout:25];('
         f'node["railway"="station"](around:{radius_m},{lat},{lon});'
         f'node["railway"="subway_entrance"](around:{radius_m},{lat},{lon});'
         f'node["highway"="bus_stop"](around:{radius_m},{lat},{lon}););out;')
    r = requests.post(OVERPASS_URL, data={"data": q}, timeout=30)
    r.raise_for_status()
    els = r.json().get("elements", [])
    if not els:
        return None
    return float(min(haversine_m(lat, lon, e["lat"], e["lon"]) for e in els))
