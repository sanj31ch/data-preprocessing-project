from pathlib import Path
import pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns
R = Path(__file__).resolve().parents[1]
raw = pd.read_csv(R/"data/raw/taxis.csv"); c = pd.read_csv(R/"data/clean/taxis_clean.csv")
S = R/"screenshots"; sns.set_theme(style="whitegrid")

# 1 missing values before
m = raw.isna().sum(); m = m[m>0]
fig, ax = plt.subplots(figsize=(8,4)); m.plot.barh(ax=ax, color="#d9534f")
ax.set_title("Missing values per column (RAW data)"); ax.set_xlabel("count"); plt.tight_layout(); plt.savefig(S/"01_missing_values_raw.png", dpi=130); plt.close()

# 2 outliers before/after
fig, axs = plt.subplots(2,3, figsize=(13,7))
for i,col in enumerate(["distance","fare"]):
    sns.boxplot(x=raw[col], ax=axs[0,i], color="#d9534f"); axs[0,i].set_title(f"RAW {col}")
    sns.boxplot(x=c[col], ax=axs[1,i], color="#5cb85c"); axs[1,i].set_title(f"CLEAN {col}")
sns.boxplot(x=raw["total"], ax=axs[0,2], color="#d9534f"); axs[0,2].set_title("RAW total")
sns.boxplot(x=c["duration_min"], ax=axs[1,2], color="#5cb85c"); axs[1,2].set_title("CLEAN duration_min")
plt.tight_layout(); plt.savefig(S/"02_outliers_before_after.png", dpi=130); plt.close()

# 3 distributions
fig, axs = plt.subplots(1,3, figsize=(14,4))
sns.histplot(c["distance"], bins=40, ax=axs[0]); axs[0].set_title("distance (clean)")
sns.histplot(c["log_distance"], bins=40, ax=axs[1], color="orange"); axs[1].set_title("log_distance (engineered)")
sns.histplot(c["duration_min"], bins=40, ax=axs[2], color="green"); axs[2].set_title("duration_min (engineered)")
plt.tight_layout(); plt.savefig(S/"03_distributions.png", dpi=130); plt.close()

# 4 hourly demand + fare
fig, axs = plt.subplots(1,2, figsize=(13,4))
c.groupby("pickup_hour").size().plot(ax=axs[0], marker="o"); axs[0].set_title("Trips by pickup hour")
sns.barplot(data=c, x="time_of_day", y="fare_per_mile", ax=axs[1], order=["night","morning","afternoon","evening","late_night"]); axs[1].set_title("Avg fare per mile by time of day")
plt.tight_layout(); plt.savefig(S/"04_time_features.png", dpi=130); plt.close()

# 5 correlation
num = c[["distance","duration_min","fare","tip","tolls","total","speed_mph","fare_per_mile","tip_pct","passengers"]]
plt.figure(figsize=(9,7)); sns.heatmap(num.corr(), annot=True, fmt=".2f", cmap="coolwarm"); plt.title("Correlation (clean + engineered)")
plt.tight_layout(); plt.savefig(S/"05_correlation.png", dpi=130); plt.close()

# 6 pipeline summary
fig, ax = plt.subplots(figsize=(9,4.5)); ax.axis("off")
import json; L = json.load(open(R/"docs/preprocessing_log.json"))
t = [["Raw rows", L["raw_shape"][0]],["Raw columns", L["raw_shape"][1]],["Missing cells (raw)", sum(L["raw_missing"].values())],
     ["Duplicates removed", L["duplicates_removed"]],["Invalid rows removed (0 distance/passengers/duration)", L["invalid_rows_removed"]],
     ["Impossible-speed rows removed", L["impossible_speed_removed"]],
     ["Outliers winsorised (dist/fare/dur)", sum(v["flagged"] for v in L["outliers"].values())],
     ["Clean rows", L["clean_shape"][0]],["Clean columns", L["clean_shape"][1]],["Missing cells (clean)", L["clean_missing_total"]]]
tb = ax.table(cellText=t, colLabels=["Step","Value"], loc="center", cellLoc="left"); tb.auto_set_font_size(False); tb.set_fontsize(10); tb.scale(1,1.6)
ax.set_title("Preprocessing summary", fontweight="bold"); plt.savefig(S/"06_pipeline_summary.png", dpi=130, bbox_inches="tight"); plt.close()
