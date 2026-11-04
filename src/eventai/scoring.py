"""7 faktoru 0-100 arasi puana cevirir ve agirlikli uygunluk skoruna birlestirir."""
from dataclasses import dataclass

from .config import WEIGHTS


def _lin(x, bad, good):
    """x=bad -> 0, x=good -> 100 (dogrusal, 0-100'e kirpilir). bad/good ters siralanabilir."""
    return max(0.0, min(100.0, (x - bad) / (good - bad) * 100))


def weather_score(temp_c, precip_mm, wind_kmh) -> float:
    s = 100.0
    s -= min(60.0, precip_mm * 20)                          # yagis
    s -= min(40.0, max(0.0, 15 - temp_c, temp_c - 25) * 3)  # ideal 15-25 C
    s -= min(30.0, max(0.0, wind_kmh - 20) * 2)             # 20 km/h ustu ruzgar
    return max(0.0, s)


def traffic_score(speed_kmh) -> float:
    return _lin(speed_kmh, 15, 50)


def transport_density_score(density) -> float:
    return _lin(density, 1.0, 0.0)  # density 0-1 (1 = tamamen dolu)


def connectivity_score(down_mbps) -> float:
    return _lin(down_mbps, 5, 50)


def conflicts_score(is_holiday: bool, n_matches: int) -> float:
    return max(0.0, 100 - 25 * n_matches - (20 if is_holiday else 0))


def reviews_score(rating) -> float:
    return _lin(rating, 1, 5)


def accessibility_score(distance_m) -> float:
    return _lin(distance_m, 2000, 300)  # <=300 m: 100, >=2 km: 0


def combine(scores: dict) -> float:
    """None olan (verisi olmayan/opsiyonel) faktorler atlanir, agirliklar yeniden normalize edilir."""
    avail = {k: v for k, v in scores.items() if v is not None}
    if not avail:
        return 0.0
    wsum = sum(WEIGHTS[k] for k in avail)
    return sum(WEIGHTS[k] * v for k, v in avail.items()) / wsum


def label(total: float) -> str:
    return "Uygun" if total >= 75 else "Orta" if total >= 50 else "Riskli"


@dataclass
class ScoreResult:
    total: float
    factors: dict   # faktor -> 0-100 puan (None = veri yok)
    raw: dict       # ham degerler (gosterim icin)

    @property
    def label(self) -> str:
        return label(self.total)
