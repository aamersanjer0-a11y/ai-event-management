# First Random Forest traffic model

Baseline vs. Random Forest for hourly district traffic speed (train 2022–2023, test 2024).
Result: MAE 1.51 → 1.28 km/h (about 15% lower), RMSE 2.20 → 1.86 km/h.

- `reports/First_Model_Results.md`: full results and discussion
- `scripts/rf_traffic.py`: trains the models and writes the result tables
- `scripts/rf_robust.py`: validation-year selection, five seeds, bootstrap interval
- `results/`: result tables (CSV)
- `figures/rf_vs_baseline.png`: MAE comparison chart

## Run

Both scripts need `model_table_hourly_district.csv.gz` (the merged hourly table). Run from the folder where you want the CSV files written:

```
pip install pandas scikit-learn numpy
python3 scripts/rf_traffic.py path/to/model_table_hourly_district.csv.gz
python3 scripts/rf_robust.py path/to/model_table_hourly_district.csv.gz
```
