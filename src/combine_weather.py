from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
files = sorted((ROOT / "data" / "weather_raw").glob("*.parquet"))

weather = pd.concat(pd.read_parquet(p) for p in files)
out = ROOT / "data" / "parquet" / "weather"
out.mkdir(parents=True, exist_ok=True)
weather.to_parquet(out / "weather.parquet", index=False)

print("weather rows:", len(weather), "| airports:", weather["airport"].nunique())