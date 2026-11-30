# Flight Reliability

Predicting whether a US domestic flight will be disrupted (cancelled or departing 15+ minutes late) from public BTS on-time data and hourly weather, with PySpark for the data pipeline.

## Data
- **Flights:** BTS Reporting Carrier On-Time Performance, Sep 2023 to Aug 2026 (21.1M flights, 36 monthly files), converted to Parquet with PySpark.
- **Weather:** hourly observations/reanalysis for 362 airports from the Open-Meteo historical API (precipitation, snowfall, wind, gusts, temperature, cloud cover, weather code), joined at both the origin and destination on local date and hour.
- **Target:** `disrupted` = cancelled or departed 15+ minutes late (about 21-24% of flights).

## Approach
- **Time-based split, no random k-fold.** Flights on the same day and route are highly related, so random folds would leak. Three non-overlapping periods:
  - Sep 2023 to Aug 2024: route history only (per route and carrier disruption rates used as a feature)
  - Sep 2024 to Aug 2025: training (30% sample, 2.1M rows)
  - Sep 2025 to Aug 2026: test (15% sample, 1.06M rows)
- **Early stopping** for XGBoost uses the last two months of the training year, then the model is refit on the full training year. The test year is never used for tuning.
- **Models compared:** a route-history lookup baseline, logistic regression, XGBoost, and XGBoost with weather.

## Results (held-out test year)

| Model | AUC | Log loss |
|---|---|---|
| No skill (predict the average) | 0.500 | 0.5576 |
| Route lookup baseline | 0.584 | 0.5546 |
| Logistic regression | 0.673 | 0.5233 |
| XGBoost | 0.685 | 0.5177 |
| XGBoost + weather | 0.708 | 0.5059 |

- Departure hour and route history are the strongest features. With weather added, weather code and precipitation at the origin and destination rank among the top features, and month and hour lose importance because they were standing in for weather.
- **Calibration:** the model ranks flights well but underpredicts the absolute rate in the test year (21.2% predicted vs 24.3% actual). The test year was worse overall than the training year, which weather does not explain. Read the output as relative risk.

## Limitations
- Weather is observed (reanalysis), not forecast. A live system would use forecasts, so the real-world gain would be somewhat smaller.
- The model cannot see same-day network effects such as a late inbound aircraft, which drive a large share of delays.
- No holiday or airport-congestion features yet.
- BTS data is published with about a two-month lag.

## Next steps
- Holiday and airport-congestion features
- Chrome extension showing historical route reliability on Google Flights

## Repo layout
```
src/download.py          download monthly BTS files
src/airports.py          airport coordinates for the weather step
src/weather.py           fetch hourly weather per airport
src/combine_weather.py   combine weather files into one table
notebooks/01_explore.ipynb
notebooks/02_spark_pipeline.ipynb
notebooks/03_model.ipynb
```

## Reproduce
Requires Python 3 and Java 17+ (Spark). On Windows, run it inside WSL2.

```
pip install -r requirements.txt
python src/download.py
python src/airports.py
python src/weather.py          # rate limited; re-run until all airports are saved
python src/combine_weather.py
```
Then run the notebooks in order. Raw data and Parquet files are not committed.