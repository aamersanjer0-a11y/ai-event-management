from eventai import scoring as sc


def test_bad_weather_scores_lower():
    assert sc.weather_score(20, 0, 5) > sc.weather_score(5, 4, 35)


def test_combine_renormalizes_missing_factors():
    full = {k: 80.0 for k in sc.WEIGHTS}
    partial = {**full, "traffic": None, "transport_density": None}
    assert abs(sc.combine(full) - 80) < 1e-9
    assert abs(sc.combine(partial) - 80) < 1e-9


def test_accessibility_and_conflicts():
    assert sc.accessibility_score(200) == 100 and sc.accessibility_score(3000) == 0
    assert sc.conflicts_score(True, 2) == 30
