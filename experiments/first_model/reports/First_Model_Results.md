# First Random Forest Traffic Model: Results

**Target:** hourly district-average traffic speed (km/h) · **Training:** 2022–2023 (83,535 district-hours) · **Test:** 2024 (40,108 district-hours) · **Baseline:** historical average (district × weekday × hour)

## 1. Model and setup

A Random Forest regressor (300 trees, `min_samples_leaf = 5`, `max_features = 0.5`) was trained on calendar, holiday, football-match and weather features: hour, weekday, month, weekend, district (one-hot), public holiday, half-day holiday, match window and hours from kick-off, rainfall, snowfall, wind speed and temperature.

No lagged traffic values were used, because events are planned days or weeks ahead and recent observations are not available at prediction time (Section 3.6). The vehicle count and the number of cells were also excluded, since they come from the same measurement as the target and would leak information.

The baseline was reproduced with the same procedure as `baseline.py` and matches Table 3.3 exactly (MAE 1.51, RMSE 2.20 km/h).

**Feature selection** was done on a separate validation year: models were trained on 2022 only and compared on 2023. The set with four weather variables (E) was best there as well, so the choice does not depend on the 2024 test data.

## 2. Overall results (2024 test data)

| Model | MAE (km/h) | RMSE (km/h) | MAE gain | RMSE gain |
|---|---|---|---|---|
| Historical average (baseline) | 1.506 | 2.198 | n/a | n/a |
| RF A: calendar only | 1.419 | 2.105 | 5.8% | 4.2% |
| RF B: + holidays | 1.284 | 1.870 | 14.7% | 14.9% |
| RF C: + football matches | 1.280 | 1.866 | 15.0% | 15.1% |
| RF D: + all 10 weather variables | 1.293 | 1.873 | 14.1% | 14.8% |
| **RF E: + 4 selected weather variables** | **1.279** | **1.857** | **15.1%** | **15.5%** |

Validation (train 2022, test 2023): baseline MAE 1.590, RF E 1.403 (best of all sets).

**Robustness.** Over five random seeds, RF E reaches MAE 1.280 ± 0.0004 and RMSE 1.859 ± 0.0002. A day-block bootstrap gives a 95% confidence interval of 11.9% to 18.5% for the MAE improvement over the baseline.

![Baseline vs. Random Forest](../figures/rf_vs_baseline.png)

## 3. Where the model improves on the baseline

| Segment | Hours | Baseline MAE | RF MAE | Gain |
|---|---|---|---|---|
| Public holiday | 1,680 | 3.75 | 1.84 | 51% |
| Heavy rain (>3 mm/h, 07:00–21:00) | 107 | 2.43 | 1.43 | 41% |
| Moderate rain (1–3 mm/h, 07:00–21:00) | 357 | 1.67 | 1.37 | 18% |
| Match window (host district) | 510 | 1.74 | 1.52 | 13% |
| Half-day holiday | 165 | 4.05 | 3.61 | 11% |
| Normal hours (no holiday, match or rain) | 32,842 | 1.37 | 1.24 | 9% |

By district (MAE gain): Kadıköy 24%, Beyoğlu 16%, Beşiktaş 15%, Şişli 11%, Sarıyer 7%. Sarıyer gains least because its speeds are high and stable (many cells are on highways and forest roads).

## 4. Findings

1. **Most of the gain comes from holiday information.** Adding holidays to the calendar features lowers MAE from 1.42 to 1.28 km/h. The baseline treats a holiday like an ordinary day, so its error on holidays is twice as large.
2. **Football matches barely change the overall error** (1.284 → 1.280). The effect is real but small (about −0.7 km/h, Figure 3.3) and applies to only 510 test hours. Within match windows, the RF is still 13% better than the baseline.
3. **Weather helps in rainy hours, not everywhere.** Adding all ten weather variables slightly worsened the overall error, while four variables (rainfall, snowfall, wind, temperature) gave the best result. Heavy-rain MAE fell from 1.76 (model without weather) to 1.43. This agrees with Attallah et al. (2022), who found that weather data helps most during rain. Variables such as humidity, cloud cover and weather code mostly add noise.
4. **Hour and district are by far the most important features** (permutation importance), followed by weekday, weekend, holiday, month and temperature. Rainfall looks small in the ranking because its effect is concentrated in few hours.
5. **The gain in ordinary hours is modest** (MAE 9%, RMSE 7%). The daily cycle is already captured well by the baseline, and the remaining error is mostly random fluctuation.

## 5. Limitations

- **The weather inputs are observed values, not forecasts.** When an event is planned in advance, only forecasts will be available, so the benefit of weather will probably be smaller in practice. This should be tested with archived forecast data.
- **Small subsets:** heavy rain has 107 test hours and snow only 22. In the snow hours the weather model was worse than the baseline, but with so few hours no conclusion should be drawn.
- **A single time split** (2022–2023 / 2024) was used; drift between years was not tested separately.
- The four districts Beşiktaş, Kadıköy, Şişli and Beyoğlu share one weather grid cell, so weather cannot explain differences between them (Section 3.9).
- Not done yet: hyperparameter tuning, XGBoost, and the public transport target.

## 6. Next steps

1. Tune hyperparameters (number of trees, leaf size, depth) on the validation year.
2. Train XGBoost on the same features and compare it with the Random Forest.
3. Repeat the experiment for public transport passengers (test period limited to 123 days in 2024).
4. Test with weather forecast data instead of observed weather.
5. Model traffic per cell (257 cells) so that predictions can be made near each venue.

## Files

`rf_traffic.py` (main script) · `rf_robust.py` (validation, seeds, bootstrap) · `rf_results_overall.csv` · `rf_results_segments.csv` · `rf_results_by_district.csv` · `rf_feature_importance.csv` · `rf_validation_2023.csv` · `rf_robustness.csv` · `../figures/rf_vs_baseline.png`
