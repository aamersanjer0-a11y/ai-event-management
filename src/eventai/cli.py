"""python -m eventai.cli evaluate            -> model karsilastirmasi (MAE/RMSE)
python -m eventai.cli score --offline       -> ornek skor"""
import argparse
from datetime import datetime
from pathlib import Path

from . import forecast, synthetic
from .pipeline import evaluate_slot
from .venues import PRESETS

ROOT = Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("evaluate")
    s = sub.add_parser("score")
    s.add_argument("--venue", type=int, default=0, help="PRESETS indeksi")
    s.add_argument("--when", default=None, help="YYYY-MM-DDTHH:00")
    s.add_argument("--offline", action="store_true")
    a = ap.parse_args()

    if a.cmd == "evaluate":
        df = synthetic.make_hourly()
        print("Veri: SENTETIK (gercek IBB CSV'leri gelince collectors/ibb.py ile degistir)\n")
        for target in ("traffic_speed", "transport_density"):
            table, fitted, best = forecast.evaluate(df, target)
            print(f"== {target} (en iyi ML: {best})\n{table.round(3)}\n")
            forecast.save(fitted, str(ROOT / "models" / f"{target}.joblib"))
    else:
        when = datetime.fromisoformat(a.when) if a.when else datetime.now().replace(
            minute=0, second=0, microsecond=0)
        r = evaluate_slot(PRESETS[a.venue], when, offline=a.offline)
        print(f"{PRESETS[a.venue].name} @ {when}: {r.total:.1f}/100 ({r.label})")
        for k, v in r.factors.items():
            print(f"  {k:18s} {'-' if v is None else f'{v:5.1f}'}")


if __name__ == "__main__":
    main()
