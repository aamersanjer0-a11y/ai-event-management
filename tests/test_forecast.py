from datetime import datetime

from eventai import forecast, synthetic


def test_ml_close_to_or_better_than_baseline_on_2024():
    df = synthetic.make_hourly()
    table, fitted, best = forecast.evaluate(df, "traffic_speed")
    assert "historical_average" in table.index and "random_forest" in table.index
    assert table.loc[best, "RMSE"] <= table.loc["historical_average", "RMSE"] * 1.1
    v = forecast.predict_value(fitted[best], datetime(2025, 3, 3, 8))
    assert 5 < v < 65
