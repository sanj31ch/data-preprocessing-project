# Data Documentation

## Source
NYC Taxi & Limousine Commission (TLC) trip records, March 2019 (yellow & green cabs) — 6,433-trip sample hosted at
https://github.com/mwaskom/seaborn-data/blob/master/taxis.csv (public, open data).

## Size
| | Rows | Columns |
|---|---|---|
| Raw | 6,433 | 14 |
| Clean | 6,280 | 38 |

## Issues found & actions
| Issue | Found | Action |
|---|---|---|
| Missing `payment` | 44 | filled `unknown` |
| Missing `pickup_zone`/`pickup_borough` | 26 each | filled `Unknown` + `*_missing` flag |
| Missing `dropoff_zone`/`dropoff_borough` | 45 each | filled `Unknown` + `*_missing` flag |
| Datetimes stored as text | 2 cols | converted to `datetime64` |
| Text columns with inconsistent typing | 6 cols | cast to string, trimmed; `passengers` → int8 |
| Duplicates | 0 | check + drop implemented (none present) |
| Impossible values (0 distance, 0 passengers, 0/negative duration) | 146 | removed |
| Impossible speed (>80 mph) | 7 | removed |
| Statistical outliers (log-scale Tukey 1.5×IQR) | distance 265, fare 187, duration 32 | flagged (`*_outlier`) and winsorised |

Final: 0 missing values (except `tip_pct_card_only`, which is intentionally NaN for non-card trips — cash tips are not recorded).

## Original columns
`pickup`, `dropoff` (timestamps) · `passengers` · `distance` (miles) · `fare`, `tip`, `tolls`, `total` (USD) · `color` (yellow/green) · `payment` · `pickup_zone`, `dropoff_zone`, `pickup_borough`, `dropoff_borough`.

## Engineered features
| Feature | Definition |
|---|---|
| `duration_min` | dropoff − pickup in minutes |
| `speed_mph` | distance / duration (hours) |
| `fare_per_mile` | fare / distance |
| `tip_pct`, `tip_pct_card_only` | tip / fare × 100 (second is card trips only) |
| `has_tip`, `has_toll` | binary flags |
| `pickup_hour`, `pickup_dayofweek`, `pickup_day_name` | datetime parts |
| `is_weekend`, `is_rush_hour` | weekend; weekday 7–9 & 16–19 h |
| `time_of_day` | night / morning / afternoon / evening / late_night |
| `same_borough` | pickup borough = dropoff borough |
| `is_airport_trip` | zone name contains "Airport" |
| `log_distance` | log(1 + distance) to reduce skew |
| `trip_group` | very_short (≤1) / short (≤3) / medium (≤7) / long (>7 mi) |
| `*_outlier` | 1 if value was flagged as an outlier |
| `*_missing` | 1 if location was originally missing |

## Pipeline order
Load → duplicates → dtypes → invalid values → missing values → outliers → speed check → feature engineering → save.
Reproduce with `python src/preprocess.py` (log written to `docs/preprocessing_log.json`).

## Limitations
Sample of one month; zone-missing trips may be trips outside NYC zones, so they were kept with a flag rather than imputed. Winsorising keeps rows but alters extreme values; use the `*_outlier` flags to undo this.
