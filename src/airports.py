from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

route_stats = pd.read_parquet(ROOT / "data" / "parquet" / "route_stats")
codes = sorted(set(route_stats["Origin"]) | set(route_stats["Dest"]))

ref = pd.read_csv("https://davidmegginson.github.io/ourairports-data/airports.csv")
ref = ref[(ref["type"] != "closed") & ref["iata_code"].isin(codes)]
ref = ref[["iata_code", "latitude_deg", "longitude_deg"]].drop_duplicates("iata_code")

print("airports in data:", len(codes), "| with coordinates:", len(ref))
print("missing:", sorted(set(codes) - set(ref["iata_code"])))
ref.to_csv(ROOT / "data" / "airports.csv", index=False)