from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from src.forecast import RISE, expected_change
from strings import CROPS, TEXT

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "clean" / "prices.csv"
FRESH_DAYS = 14  # ignore markets with older prices
MIN_DAYS = 30    # ignore markets with very little data


def distance_km(lat1, lon1, lat2, lon2):
    """Straight-line distance between two points on the Earth."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 6371 * 2 * np.arcsin(np.sqrt(a))


st.set_page_config(page_title="Mandi Price Advisor")
lang = st.radio("Language / भाषा", ["en", "mr"], horizontal=True,
                format_func={"en": "English", "mr": "मराठी"}.get)
t = TEXT[lang]
st.title(t["title"])

if not DATA.exists():
    st.info(t["no_data"])
    st.stop()

prices = pd.read_csv(DATA, parse_dates=["date"])
crop = st.selectbox(t["crop"], sorted(prices["crop"].unique()), key="crop",
                    format_func=lambda c: CROPS.get(c, {}).get(lang, c))
of_crop = prices[prices["crop"] == crop]
cutoff = of_crop["date"].max() - pd.Timedelta(days=FRESH_DAYS)
info = of_crop.groupby("market")["date"].agg(["count", "max"])
usable = info[(info["count"] >= MIN_DAYS) & (info["max"] >= cutoff)].index
if usable.empty:
    st.info(t["no_market"])
    st.stop()
market = st.selectbox(t["market"], sorted(usable), key="market")

series = of_crop[of_crop["market"] == market].groupby("date")["price"].median().sort_index()
chart = pd.DataFrame({
    t["daily"]: series,
    t["avg7"]: series.rolling("7D").mean(),
    t["avg30"]: series.rolling("30D").mean(),
})

st.metric(t["price_on"].format(date=f"{series.index[-1]:%d-%m-%Y}"),
          t["per_quintal"].format(price=f"{series.iloc[-1]:,.0f}"))
st.subheader(t["next7"])
caution = st.empty()
score_file = ROOT / "data" / "accuracy.csv"
scores = pd.read_csv(score_file).set_index("crop") if score_file.exists() else None
if scores is None or crop not in scores.index:
    st.info(t["run_forecast"])
else:
    score = scores.loc[crop]
    change = expected_change(series, score["method"])
    if change is None:
        st.info(t["thin"])
    else:
        if change > score["trigger"]:
            st.success(t["wait_" + score["method"]])
        else:
            st.warning(t["sell"].format(rise=f"{RISE:.0%}"))
        if crop == "Tomato":
            st.caption(t["tomato"])
        st.caption(t["score"].format(hint=f"{score['hint_right']:.0f}",
                                     always=f"{score['always_sell_right']:.0f}"))

fig = px.line(chart, labels={"value": t["axis"], "date": "", "variable": ""})
fig.update_layout(height=340, legend={"orientation": "h", "y": -0.2},
                  margin={"l": 0, "r": 0, "t": 10})
st.plotly_chart(fig, config={"displayModeBar": False})

st.subheader(t["nearby"])
places = pd.read_csv(ROOT / "markets.csv").set_index("market")
if market not in places.index:
    st.info(t["add_market"].format(market=market))
    st.stop()

latest = of_crop.sort_values("date").groupby("market").tail(1).set_index("market")
others = latest[(latest["date"] >= cutoff) & (latest.index != market)].join(places, how="inner")
here = places.loc[market]
others["km"] = distance_km(here["lat"], here["lon"], others["lat"], others["lon"])
nearest = others.nsmallest(3, "km")

if nearest.empty:
    st.info(t["no_other"])
else:
    typical = nearest["price"].median()
    gap = series.iloc[-1] / typical - 1
    if abs(gap) > 0.10:
        key = "unusual_low" if gap < 0 else "unusual_high"
        caution.error(t[key].format(market=market, gap=f"{abs(gap):.0%}"))
    best = nearest["price"].idxmax()
    if nearest.loc[best, "price"] <= series.iloc[-1]:
        st.write(t["no_travel"].format(market=market))
        best = None
    else:
        more = nearest.loc[best, "price"] - series.iloc[-1]
        st.write(t["pays_more"].format(best=best, more=f"{more:,.0f}", market=market))
    for name, row in nearest.iterrows():
        star = f" ⭐ {t['highest']}" if name == best else ""
        line = t["row"].format(price=f"{row['price']:,.0f}", km=f"{row['km']:.0f}",
                               date=f"{row['date']:%d-%m}")
        st.markdown(f"**{name}**{star}  \n{line}")
    st.caption(t["distance_note"])
