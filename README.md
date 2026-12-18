# NYC Taxi Trips — Data Cleaning & Feature Engineering

End-to-end preprocessing of a real-world dataset (6,433 trips → 6,280 clean rows, 38 columns).

## Structure
```
data/raw/taxis.csv            original public data
data/clean/taxis_clean.csv    cleaned + engineered dataset
src/preprocess.py             full pipeline script
src/make_figures.py           generates screenshots
notebooks/preprocessing.ipynb step-by-step notebook with outputs
docs/DATA_DOCUMENTATION.md    data dictionary, issues, features
docs/preprocessing_log.json   machine-readable pipeline log
screenshots/                  output evidence
```
## Run
```bash
pip install -r requirements.txt
python src/preprocess.py
python src/make_figures.py
```
## Summary
- Missing: payment/zone/borough handled (`unknown` + flags)
- Types: datetimes parsed, categoricals/ints cast
- Invalid: 146 impossible rows + 7 impossible-speed rows removed
- Outliers: log-IQR flag + winsorise (distance, fare, duration)
- Features: duration, speed, fare/mile, tip %, hour/day/weekend/rush-hour, time of day, airport, same-borough, log distance, trip group

Data source: NYC TLC trip records via https://github.com/mwaskom/seaborn-data
