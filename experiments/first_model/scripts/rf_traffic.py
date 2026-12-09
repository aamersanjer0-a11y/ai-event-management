"""t14: First Random Forest traffic model (target: traffic_speed_kmh).
Train 2022-2023, test 2024. Baseline: historical average (district, weekday, hour).
Inputs: calendar + holiday + match + weather only. Past traffic values (lags) are NOT used,
because events are planned days or weeks ahead."""
import numpy as np, pandas as pd, json
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance

import sys
SRC = sys.argv[1] if len(sys.argv) > 1 else "model_table_hourly_district.csv.gz"  # path to the merged hourly table
T = "traffic_speed_kmh"
df = pd.read_csv(SRC, parse_dates=["datetime"], low_memory=False)
df["match_hour_offset"] = df["match_hour_offset"].fillna(0)
df = df[df[T].notna()].copy()
df["dayofyear"] = df.datetime.dt.dayofyear
dist = pd.get_dummies(df["district"], prefix="d").astype(int)
df = pd.concat([df, dist], axis=1)
D = list(dist.columns)

CAL = ["hour", "weekday", "month", "weekend"] + D
HOL = ["holiday", "half_day_holiday"]
MAT = ["match_window", "match_hour_offset"]
WEA = ["temperature_c", "apparent_temperature_c", "humidity_pct", "precipitation_mm", "rain_mm",
       "snowfall_cm", "weather_code", "cloud_cover_pct", "wind_speed_kmh", "wind_gust_kmh"]
SETS = {"A: calendar": CAL, "B: calendar+holiday": CAL + HOL, "C: calendar+holiday+match": CAL + HOL + MAT,
        "D: calendar+holiday+match+all weather (10 vars)": CAL + HOL + MAT + WEA,
        "E: calendar+holiday+match+4 weather": CAL + HOL + MAT + ["rain_mm", "snowfall_cm", "wind_speed_kmh", "temperature_c"]}

train, test = df[df.year <= 2023].copy(), df[df.year == 2024].copy()
print("train", len(train), "test", len(test))

# baseline (same as baseline.py)
prof = train.groupby(["district", "weekday", "hour"])[T].mean().rename("base").reset_index()
test = test.merge(prof, on=["district", "weekday", "hour"], how="left")
def m(y, p): 
    e = p - y; return float(np.abs(e).mean()), float(np.sqrt((e**2).mean()))

rows, preds = [], {}
for name, feats in SETS.items():
    rf = RandomForestRegressor(n_estimators=300, min_samples_leaf=5, max_features=0.5,
                               n_jobs=-1, random_state=42)
    rf.fit(train[feats], train[T])
    p = rf.predict(test[feats]); preds[name] = p
    mae, rmse = m(test[T].values, p)
    rows.append({"model": "RF " + name, "MAE": mae, "RMSE": rmse})
    if name.startswith("E"):
        rf_full, feats_full = rf, feats
mae, rmse = m(test[T].values, test["base"].values)
rows.insert(0, {"model": "historical average (baseline)", "MAE": mae, "RMSE": rmse})
overall = pd.DataFrame(rows).round(3)
b = overall.iloc[0]
overall["MAE_gain_%"] = ((b.MAE - overall.MAE) / b.MAE * 100).round(1)
overall["RMSE_gain_%"] = ((b.RMSE - overall.RMSE) / b.RMSE * 100).round(1)
print(overall.to_string(index=False))

test["rf"] = preds["E: calendar+holiday+match+4 weather"]
def seg(mask, label):
    g = test[mask]; 
    bm, br = m(g[T].values, g.base.values); rm, rr = m(g[T].values, g.rf.values)
    return {"segment": label, "n": len(g), "base_MAE": bm, "RF_MAE": rm, "MAE_gain_%": (bm-rm)/bm*100,
            "base_RMSE": br, "RF_RMSE": rr, "RMSE_gain_%": (br-rr)/br*100}
S = []
S.append(seg(test.index == test.index, "All test hours (2024)"))
for d in sorted(test.district.unique()): S.append(seg(test.district == d, d))
day = test.hour.between(7, 21)
S.append(seg(day & (test.rain_mm > 3), "Heavy rain >3mm (07-21)"))
S.append(seg(day & test.rain_mm.between(1, 3), "Moderate rain 1-3mm (07-21)"))
S.append(seg(day & (test.rain_mm == 0) & (test.snowfall_cm == 0), "Dry weather (07-21)"))
S.append(seg(test.holiday == 1, "Public holiday"))
S.append(seg(test.half_day_holiday == 1, "Half-day holiday"))
S.append(seg((test.match_window == 1), "Match window (host district)"))
S.append(seg((test.holiday == 0) & (test.match_window == 0) & (test.rain_mm == 0), "Normal hours"))
seg_df = pd.DataFrame(S).round(2)
print(seg_df.to_string(index=False))

# per-district table
pd_rows = []
for d in sorted(test.district.unique()):
    g = test[test.district == d]
    bm, br = m(g[T].values, g.base.values); rm, rr = m(g[T].values, g.rf.values)
    pd_rows.append({"district": d, "n": len(g), "mean_actual": g[T].mean(), "base_MAE": bm, "base_RMSE": br, "RF_MAE": rm, "RF_RMSE": rr})
dist_df = pd.DataFrame(pd_rows).round(2)

# feature importance
imp_imp = pd.Series(rf_full.feature_importances_, index=feats_full)
samp = test.sample(8000, random_state=1)
pi = permutation_importance(rf_full, samp[feats_full], samp[T], n_repeats=5, random_state=0, n_jobs=-1,
                            scoring="neg_mean_absolute_error")
imp = pd.DataFrame({"feature": feats_full, "impurity": imp_imp.values, "perm_MAE_increase": pi.importances_mean}).sort_values("perm_MAE_increase", ascending=False).round(4)
print(imp.head(12).to_string(index=False))

overall.to_csv("rf_results_overall.csv", index=False)
seg_df.to_csv("rf_results_segments.csv", index=False)
dist_df.to_csv("rf_results_by_district.csv", index=False)
imp.to_csv("rf_feature_importance.csv", index=False)
test[["datetime", "district", T, "base", "rf"]].round(2).to_csv("rf_predictions_2024.csv.gz", index=False)
