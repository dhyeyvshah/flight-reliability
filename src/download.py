import shutil
import urllib.request
import zipfile
from pathlib import Path

URL = (
    "https://transtats.bts.gov/PREZIP/"
    "On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{year}_{month}.zip"
)
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

# September 2023 through August 2026 (36 months)
MONTHS = [(y, m) for y in range(2023, 2027) for m in range(1, 13) if (2023, 9) <= (y, m) <= (2026, 8)]


def download_month(year, month):
    csv_path = DATA_DIR / f"ontime_{year}_{month:02d}.csv"
    if csv_path.exists():
        print(f"{year}-{month:02d}: already downloaded")
        return

    zip_path = DATA_DIR / f"ontime_{year}_{month:02d}.zip"
    print(f"{year}-{month:02d}: downloading...")

    request = urllib.request.Request(
        URL.format(year=year, month=month), headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(request) as response, open(zip_path, "wb") as f:
        shutil.copyfileobj(response, f)

    with zipfile.ZipFile(zip_path) as z:
        csv_name = next(name for name in z.namelist() if name.endswith(".csv"))
        with z.open(csv_name) as source, open(csv_path, "wb") as target:
            shutil.copyfileobj(source, target)

    zip_path.unlink()


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for year, month in MONTHS:
        try:
            download_month(year, month)
        except Exception as e:
            print(f"{year}-{month:02d}: failed ({e})")