import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "weather_raw"
OUT_DIR.mkdir(parents=True, exist_ok=True)

URL = "https://archive-api.open-meteo.com/v1/archive"
HOURLY = ["temperature_2m", "precipitation", "snowfall", "wind_speed_10m",
          "wind_gusts_10m", "cloud_cover", "weather_code"]

airports = pd.read_csv(ROOT / "data" / "airports.csv")
pbi = pd.DataFrame([{"iata_code": "PBI", "latitude_deg": 26.6832, "longitude_deg": -80.0956}])
airports = pd.concat([airports, pbi], ignore_index=True)


def fetch(lat, lon):
    params = {
        "latitude": lat, "longitude": lon,
        "start_date": "2023-09-01", "end_date": "2026-08-31",
        "hourly": ",".join(HOURLY), "timezone": "auto",
    }
    for attempt in range(8):
        r = requests.get(URL, params=params, timeout=60)
        if r.status_code == 200:
            return pd.DataFrame(r.json()["hourly"])
        print(f"  status {r.status_code}: {r.text[:150]}")
        if "daily" in r.text.lower():
            raise SystemExit("Daily limit hit. Re-run tomorrow; saved airports are kept.")
        time.sleep(60 * (attempt + 1))
    raise RuntimeError("API kept failing")


for i, row in enumerate(airports.itertuples(), start=1):
    path = OUT_DIR / f"{row.iata_code}.parquet"
    if path.exists():
        continue
    print(f"[{i}/{len(airports)}] {row.iata_code}")
    df = fetch(row.latitude_deg, row.longitude_deg)
    df["airport"] = row.iata_code
    df["date"] = df["time"].str[:10]
    df["hour"] = df["time"].str[11:13].astype(int)
    df.drop(columns="time").to_parquet(path, index=False)
    time.sleep(5)

# combine into one table for Spark
weather = pd.concat(pd.read_parquet(p) for p in sorted(OUT_DIR.glob("*.parquet")))
out = ROOT / "data" / "parquet" / "weather"
out.mkdir(parents=True, exist_ok=True)
weather.to_parquet(out / "weather.parquet", index=False)
print("weather rows:", len(weather), "| airports:", weather["airport"].nunique())