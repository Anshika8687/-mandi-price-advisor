"""Combine data/raw/*.csv into one tidy file: data/clean/prices.csv."""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

# Other spellings of the same market, after "APMC" has been removed.
ALIASES = {
    "AGRICULTURE PRODUCE MARKET COMITEE CHANDWAD": "Chandwad",
    "Chandvad": "Chandwad",
    "Pimpalgaon": "Pimpalgaon Baswant",
    "SHRI.SIDDHESHWAR": "Solapur",
}


def market_name(name):
    name = " ".join(re.sub(r"\bAPMC\b", " ", name).split())
    return ALIASES.get(name, name)


def clean(df):
    df = df.rename(columns=str.lower).rename(
        columns={"commodity": "crop", "arrival_date": "date", "modal_price": "price"})
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="coerce")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    for column in ["district", "market", "crop", "variety"]:
        df[column] = df[column].astype(str).str.strip()
    df["market"] = df["market"].map(market_name)
    df = df.dropna(subset=["date", "price"])
    df = df[df["price"] > 0].drop_duplicates()

    # Keep the most frequently reported variety of each crop.
    main_variety = df.groupby("crop")["variety"].agg(lambda v: v.mode().iat[0])
    df = df[df["variety"] == df["crop"].map(main_variety)]

    # One price per market per day (several grades may be reported).
    keys = ["crop", "variety", "district", "market", "date"]
    return df.groupby(keys, as_index=False)["price"].median()


def main():
    files = list((ROOT / "data" / "raw").glob("*.csv"))
    if not files:
        raise SystemExit("No files in data/raw. Run fetch.py first.")
    df = clean(pd.concat([pd.read_csv(f) for f in files], ignore_index=True))
    out = ROOT / "data" / "clean"
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "prices.csv", index=False)

    summary = df.groupby(["crop", "market"], as_index=False).agg(
        days=("date", "count"), last=("date", "max"))
    summary = summary.sort_values(["crop", "days"], ascending=[True, False])
    summary.to_csv(ROOT / "data" / "summary.csv", index=False)
    print(summary.groupby("crop").head(8).to_string(index=False))


if __name__ == "__main__":
    main()