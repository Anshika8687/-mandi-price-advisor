"""Download mandi price history from data.gov.in into data/raw/."""
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
URL = "https://api.data.gov.in/resource/35985678-0d79-46b4-9ed6-6f13308a1d24"
STATE = "Maharashtra"
DISTRICTS = ["Pune", "Nashik", "Ahmednagar", "Solapur", "Satara"]
CROPS = ["Onion", "Tomato", "Soyabean"]  # Agmarknet spells it "Soyabean"
DAYS = 400
PAGE = 1000


def get_page(params):
    for attempt in range(1, 4):
        try:
            r = requests.get(URL, params=params, timeout=60,
                             headers={"User-Agent": "Mozilla/5.0"})
            r.raise_for_status()
            return r.json().get("records", [])
        except (requests.RequestException, ValueError) as error:
            # Do not print the error text: it contains your API key.
            print(f"  attempt {attempt} failed ({type(error).__name__})")
            time.sleep(5 * attempt)
    raise SystemExit("data.gov.in is not responding. Check your key or try later.")


def fetch(key, district, crop):
    rows, offset = [], 0
    while True:
        page = get_page({
            "api-key": key, "format": "json", "limit": PAGE, "offset": offset,
            "filters[State]": STATE,
            "filters[District]": district,
            "filters[Commodity]": crop,
        })
        if not page:
            return rows
        rows += page
        offset += len(page)  # the server may return fewer than PAGE rows
        print(f"  {district} {crop}: {offset} rows", end="\r")


def main():
    key_file = ROOT / "api_key.txt"
    if not key_file.exists():
        raise SystemExit("Create api_key.txt in the project folder first.")
    key = key_file.read_text(encoding="utf-8-sig").strip()

    out = ROOT / "data" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    cutoff = pd.Timestamp.today().normalize() - pd.Timedelta(days=DAYS)

    for district in DISTRICTS:
        for crop in CROPS:
            df = pd.DataFrame(fetch(key, district, crop))
            if df.empty:
                print(f"{district} {crop}: no data (check spelling)")
                continue
            dates = pd.to_datetime(df["Arrival_Date"], format="%d/%m/%Y", errors="coerce")
            df = df[dates >= cutoff]
            df.to_csv(out / f"{district}_{crop}.csv", index=False)
            print(f"{district} {crop}: saved {len(df)} recent rows      ")


if __name__ == "__main__":
    main()
