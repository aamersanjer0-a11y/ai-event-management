from datetime import datetime, timedelta

from eventai.pipeline import evaluate_slot
from eventai.recommend import recommend_times, recommend_venues
from eventai.venues import PRESETS


def _ev(v, t):
    return evaluate_slot(v, t, offline=True)


def test_offline_score_in_range_and_deterministic():
    t = datetime(2030, 6, 1, 18)
    a, b = _ev(PRESETS[0], t), _ev(PRESETS[0], t)
    assert 0 <= a.total <= 100 and a.total == b.total
    assert set(a.factors) == {"weather", "traffic", "transport_density", "connectivity",
                              "conflicts", "reviews", "accessibility"}


def test_recommendations_sorted():
    when = datetime.now() + timedelta(days=5)
    times = recommend_times(PRESETS[0], when, _ev)
    totals = [x[1].total for x in times]
    assert totals == sorted(totals, reverse=True)
    assert len(recommend_venues(PRESETS, when, _ev)) == 3
