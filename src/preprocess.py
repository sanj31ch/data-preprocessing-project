"""
Preprocessing pipeline: NYC Taxi Trips (March 2019, yellow + green cabs)
Source: https://github.com/mwaskom/seaborn-data (taxis.csv), derived from NYC TLC Trip Record Data.
Run:  python src/preprocess.py
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/taxis.csv"
OUT = ROOT / "data/clean/taxis_clean.csv"
LOG = ROOT / "docs/preprocessing_log.json"
log = {}

# 1. LOAD ---------------------------------------------------------------
df = pd.read_csv(RAW)
log["raw_shape"] = list(df.shape)
log["raw_missing"] = df.isna().sum().to_dict()

# 2. DUPLICATES ---------------------------------------------------------
log["duplicates_removed"] = int(df.duplicated().sum())
df = df.drop_duplicates().reset_index(drop=True)

# 3. DATA TYPES ---------------------------------------------------------
df["pickup"] = pd.to_datetime(df["pickup"], errors="coerce")
df["dropoff"] = pd.to_datetime(df["dropoff"], errors="coerce")
for c in ["color", "payment", "pickup_zone", "dropoff_zone", "pickup_borough", "dropoff_borough"]:
    df[c] = df[c].astype("string").str.strip()
df["passengers"] = df["passengers"].astype("int8")
log["bad_datetimes_dropped"] = int(df[["pickup", "dropoff"]].isna().any(axis=1).sum())
df = df.dropna(subset=["pickup", "dropoff"])

# 4. INVALID / IMPOSSIBLE VALUES ---------------------------------------
n = len(df)
df["duration_min"] = (df["dropoff"] - df["pickup"]).dt.total_seconds() / 60
invalid = (df["duration_min"] <= 0) | (df["distance"] <= 0) | (df["passengers"] <= 0) | (df["fare"] <= 0)
log["invalid_rows_removed"] = int(invalid.sum())   # zero distance/passengers/duration
df = df[~invalid].copy()

# 5. MISSING VALUES -----------------------------------------------------
# payment: categorical -> "unknown" (keeps rows, avoids guessing)
df["payment"] = df["payment"].fillna("unknown")
# zones/boroughs: borough-level missing -> "Unknown"; zone -> "Unknown"
for c in ["pickup_zone", "dropoff_zone", "pickup_borough", "dropoff_borough"]:
    df[c + "_missing"] = df[c].isna().astype("int8")   # keep a missingness flag
    df[c] = df[c].fillna("Unknown")

# 6. OUTLIERS (IQR on log scale for right-skewed variables, flag + cap) -
def iqr_bounds(s, k=1.5):
    q1, q3 = s.quantile([.25, .75]); i = q3 - q1
    return q1 - k * i, q3 + k * i

log["outliers"] = {}
for c in ["distance", "fare", "duration_min"]:
    lo, hi = iqr_bounds(np.log1p(df[c]), k=1.5)      # Tukey fences on log scale (data is right-skewed)
    lo, hi = np.expm1(lo), np.expm1(hi)
    mask = (df[c] < lo) | (df[c] > hi)
    df[f"{c}_outlier"] = mask.astype("int8")
    log["outliers"][c] = {"lower": round(float(lo), 2), "upper": round(float(hi), 2), "flagged": int(mask.sum())}
    df[c] = df[c].clip(lower=max(lo, 0), upper=hi)   # winsorise
# implausible speed (> 80 mph) = data error -> drop
df["speed_mph"] = df["distance"] / (df["duration_min"] / 60)
bad_speed = df["speed_mph"] > 80
log["impossible_speed_removed"] = int(bad_speed.sum())
df = df[~bad_speed].copy()
# long trips > 3h are logging errors
long_trip = df["duration_min"] > 180
log["trips_over_3h_removed"] = int(long_trip.sum())
df = df[~long_trip].copy()

# 7. FEATURE ENGINEERING ------------------------------------------------
df["pickup_hour"] = df["pickup"].dt.hour.astype("int8")
df["pickup_dayofweek"] = df["pickup"].dt.dayofweek.astype("int8")
df["pickup_day_name"] = df["pickup"].dt.day_name()
df["is_weekend"] = (df["pickup_dayofweek"] >= 5).astype("int8")
df["time_of_day"] = pd.cut(df["pickup_hour"], [-1, 5, 11, 16, 20, 23],
                           labels=["night", "morning", "afternoon", "evening", "late_night"]).astype("string")
df["is_rush_hour"] = (df["pickup_dayofweek"] < 5) & df["pickup_hour"].isin([7, 8, 9, 16, 17, 18, 19])
df["is_rush_hour"] = df["is_rush_hour"].astype("int8")
df["speed_mph"] = df["distance"] / (df["duration_min"] / 60)
df["fare_per_mile"] = df["fare"] / df["distance"]
df["tip_pct"] = np.where(df["fare"] > 0, df["tip"] / df["fare"] * 100, 0).round(2)
df["has_tip"] = (df["tip"] > 0).astype("int8")
df["has_toll"] = (df["tolls"] > 0).astype("int8")
df["same_borough"] = (df["pickup_borough"] == df["dropoff_borough"]).astype("int8")
df["is_airport_trip"] = (df["pickup_zone"].str.contains("Airport", na=False) |
                         df["dropoff_zone"].str.contains("Airport", na=False)).astype("int8")
df["log_distance"] = np.log1p(df["distance"]).round(4)
df["trip_group"] = pd.cut(df["distance"], [0, 1, 3, 7, np.inf], labels=["very_short", "short", "medium", "long"]).astype("string")
df["speed_mph"] = df["speed_mph"].round(2); df["fare_per_mile"] = df["fare_per_mile"].round(2)
df["duration_min"] = df["duration_min"].round(2)
# cash trips don't record tips -> tip_pct only meaningful for card payments
df["tip_pct_card_only"] = df["tip_pct"].where(df["payment"] == "credit card")

# 8. SAVE ---------------------------------------------------------------
df = df.reset_index(drop=True)
df.to_csv(OUT, index=False)
log["clean_shape"] = list(df.shape)
log["clean_missing_total"] = int(df.drop(columns="tip_pct_card_only").isna().sum().sum())
LOG.write_text(json.dumps(log, indent=2, default=str))
print(json.dumps(log, indent=2, default=str))
