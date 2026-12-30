"""The 'sell now or wait' rules and their accuracy check on past data."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RISE = 0.05          # say "wait" only if a rise of more than 5% is expected
TEST_DAYS = 90       # the most recent days are kept for the final score
METHODS = ["trend", "average"]
NEVER = 99           # a trigger this high means "never say wait"
TRIGGERS = [0.05, 0.08, 0.12, 0.16, 0.20, NEVER]


def expected_change(history, method):
    """Expected 7-day change (0.05 means +5%), or None if data is too thin.

    history: prices indexed by date, ending on the day of the decision.
    """
    today = history.index[-1]
    month = history[history.index > today - pd.Timedelta(days=30)]
    if len(month) < 12:
        return None
    price = history.iloc[-1]
    if method == "average":
        # Prices tend to move back towards their 30-day average.
        return month.mean() / price - 1
    # "trend": continue the straight line through the last 14 days.
    recent = history[history.index > today - pd.Timedelta(days=14)]
    if len(recent) < 4:
        return None
    days = (recent.index - recent.index[0]).days
    slope = np.polyfit(days, recent.values, 1)[0]
    return slope * 7 / price


def backtest(prices):
    rows = []
    for (crop, market), group in prices.groupby(["crop", "market"]):
        series = group.groupby("date")["price"].median().sort_index()
        for i, (day, price) in enumerate(series.items()):
            later = series[(series.index >= day + pd.Timedelta(days=7))
                           & (series.index <= day + pd.Timedelta(days=10))]
            if later.empty:
                continue
            rose = later.iloc[0] > price * (1 + RISE)
            for method in METHODS:
                change = expected_change(series.iloc[: i + 1], method)
                if change is not None:
                    rows.append((crop, method, day, change, rose))
    return pd.DataFrame(rows, columns=["crop", "method", "date", "change", "rose"])


def summarise(results):
    """Pick a rule and trigger per crop on older data, then score it on recent data."""
    split = results["date"].max() - pd.Timedelta(days=TEST_DAYS)
    rows = []
    for crop, data in results.groupby("crop"):
        # Older cases must have their outcome known before the test period.
        older = data[data["date"] <= split - pd.Timedelta(days=10)]
        recent = data[data["date"] > split]
        if older.empty or recent.empty:
            continue
        choices = []
        for method, cases in older.groupby("method"):
            for trigger in TRIGGERS:
                right = ((cases["change"] > trigger) == cases["rose"]).mean()
                choices.append((right, trigger, method))
        _, trigger, best = max(choices)  # a tie goes to the more careful trigger
        test = recent[recent["method"] == best]
        if test.empty:
            continue
        test = test.assign(wait=test["change"] > trigger)
        waits = test[test["wait"]]
        rows.append({
            "crop": crop,
            "method": best,
            "trigger": trigger,
            "cases": len(test),
            "hint_right": round(100 * (test["wait"] == test["rose"]).mean()),
            "always_sell_right": round(100 * (~test["rose"]).mean()),
            "wait_hints": len(waits),
            "wait_hints_right": int(waits["rose"].sum()),
        })
    return pd.DataFrame(rows)


def main():
    prices = pd.read_csv(ROOT / "data" / "clean" / "prices.csv", parse_dates=["date"])
    table = summarise(backtest(prices))
    table.to_csv(ROOT / "data" / "accuracy.csv", index=False)
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
