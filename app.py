from base64 import b64encode
from datetime import date
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import requests
import streamlit as st

from src.forecast import RISE, expected_change
from strings import CROPS, TEXT

ROOT = Path(__file__).parent
ICONS = {"Onion": "🧅", "Soyabean": "🫘", "Tomato": "🍅"}
PAGES = [("dash", "🏠"), ("trends", "📈"), ("compare", "⚖️"), ("insights", "💡"),
         ("about", "ℹ️"), ("feedback", "💬")]
WORDS = """dash|Dashboard|डैशबोर्ड|डॅशबोर्ड
trends|Price trends|भाव का रुझान|भावाचा कल
compare|Market comparison|मंडी तुलना|बाजार तुलना
insights|Insights|मुख्य बातें|ठळक माहिती
about|About|जानकारी|माहिती
feedback|Feedback|आपकी राय|तुमचे मत
home|Home|होम|होम
h1|Smart Decisions.|सोच-समझकर फ़ैसला।|विचारपूर्वक निर्णय.
h2|Better Crop Prices.|फसल का बेहतर भाव।|पिकाला चांगला भाव.
sub|See mandi prices, compare nearby markets and get a simple sell or wait hint.|मंडी भाव देखें, तुलना करें और सलाह पाएँ।|बाजारभाव पहा, तुलना करा आणि सल्ला मिळवा.
go|Explore dashboard|डैशबोर्ड खोलें|डॅशबोर्ड उघडा
welcome|Welcome!|स्वागत है!|स्वागत आहे!
advice|Recommendation|सलाह|सल्ला
range|30-day range|30 दिन का दायरा|३० दिवसांची श्रेणी
weather|Weather now (not used in the hint)|अभी का मौसम (सलाह में शामिल नहीं)|सध्याचे हवामान (सल्ल्यात समावेश नाही)
mission|To make open mandi prices easy for farmers to read.|खुले मंडी भाव किसानों के लिए आसान बनाना।|खुले बाजारभाव शेतकऱ्यांसाठी सोपे करणे.
comment|Any suggestions? Do not write your name or phone number.|कोई सुझाव? नाम या फ़ोन नंबर न लिखें।|काही सूचना? नाव किंवा फोन नंबर लिहू नका.
send|Submit feedback|राय भेजें|मत पाठवा
rate|Please choose a face first.|पहले एक चेहरा चुनें।|आधी एक चेहरा निवडा.
thanks|Thank you!|धन्यवाद!|धन्यवाद!
history|Historical trends|पुराने भाव|जुने भाव
settings|Settings|सेटिंग|सेटिंग
dark|Dark mode|डार्क मोड|डार्क मोड
days|days|दिन|दिवस
save|Download data|डेटा डाउनलोड करें|डेटा डाउनलोड करा
pref|Your crop and market choice stays for this visit.|आपकी फसल और मंडी का चुनाव इस सत्र तक रहेगा।|तुमची पीक आणि बाजार निवड या भेटीपुरती राहील.
steps|How it works|यह कैसे काम करता है|हे कसे काम करते
s1|Select crop and mandi|फसल और मंडी चुनें|पीक आणि बाजार निवडा
s2|See price and trend|भाव और रुझान देखें|भाव आणि कल पहा
s3|Decide with care|सोचकर तय करें|विचार करून ठरवा"""
W = {k: dict(zip(["en", "hi", "mr"], v)) for k, *v in (line.split("|") for line in WORDS.splitlines())}
def make_css(dark):
    bg, card, ink, soft, line, side = (("#0b120c", "#131d15", "#f1f6ee", "#a7b5a5", "#28382a", "#0f1810") if dark
                                       else ("#f6f8f1", "#ffffff", "#14261a", "#55665a", "#dfe7d8", "#ffffff"))
    return f"""<style>
header[data-testid="stHeader"]{{background:transparent}}
.stApp{{background:{bg};color:{ink}}}.block-container{{max-width:1150px;padding-top:2.5rem}}
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label{{color:{ink}}}
[data-testid="stSidebar"]{{background:{side};border-right:1px solid {line}}}
[data-baseweb="select"]>div,[data-baseweb="popover"] ul,textarea,
button[kind="secondary"]{{background:{card}!important;color:{ink}!important;border-color:{line}!important}}
[data-baseweb="select"] *,[data-baseweb="popover"] li{{color:{ink}!important}}
button[kind="primary"]{{background:{"#a8d45a" if dark else "#1e4620"}!important;border:0!important;border-radius:8px}}
button[kind="primary"] p{{color:{"#10200f" if dark else "#fff"}!important;font-weight:700}}
.stApp h1,.stApp h2,.stApp h3{{font-family:Georgia,'Noto Serif Devanagari',serif}}
.ph{{position:relative;overflow:hidden;border-radius:22px;min-height:470px;
 background:linear-gradient(170deg,#dfeefa,#f7ecc8 55%,#9dbb6a)}}
.ph img.bg{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;animation:zoom 18s ease-in-out infinite alternate}}
.ph .veil{{position:absolute;inset:0;background:linear-gradient(90deg,{bg} 18%,{bg}bb 45%,transparent 75%)}}
.ph .txt{{position:relative;padding:60px 34px;max-width:560px;animation:up 1s ease both}}
.ph h1{{font-size:clamp(2rem,5vw,3.4rem);line-height:1.15;margin:0}}
.ph h1 span{{display:block;color:{"#a8d45a" if dark else "#3f6b24"}}}
.leaf{{position:absolute;top:-40px;font-size:1.8rem;animation:fall 11s linear infinite}}
.float{{position:absolute;right:22px;bottom:22px;background:#17301bcc;color:#fff;border-radius:14px;
 padding:14px 20px;animation:bob 4s ease-in-out infinite}}.float b{{display:block;font-size:1.6rem}}
.band{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;background:#17361c;
 color:#fff;border-radius:16px;padding:26px;text-align:center;margin:16px 0}}.band b{{display:block;font-size:1.9rem}}
@keyframes zoom{{to{{transform:scale(1.15) translateX(-2%)}}}}
@keyframes fall{{to{{transform:translate(-90px,560px) rotate(300deg)}}}}
@media (max-width:640px){{.float{{display:none}}.ph .veil{{background:{bg}bb}}}}
@media (prefers-reduced-motion:reduce){{.ph img.bg,.leaf,.float{{animation:none}}}}
.dh{{border-radius:24px;padding:70px 36px 30px;color:#fff;background-size:cover;background-position:center}}
.dh h1,.dh p{{color:#fff!important}}.dh h1{{font-size:clamp(2.2rem,6vw,3.8rem);line-height:1.1;margin:0;
 animation:up .9s ease both}}.dh h1 span{{display:block;color:#a8d45a}}.dh p{{max-width:440px}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin-top:40px;
 background:#0b120ccc;border:1px solid #ffffff1f;border-radius:16px;padding:16px}}
.stats b{{display:block;font-size:1.5rem;color:#a8d45a}}
.hero{{border-radius:24px;padding:56px 36px;background:linear-gradient(120deg,{card} 40%,{'#1f3320' if dark else '#e4f3c8'});
 border:1px solid {line};display:flex;gap:20px;align-items:center;justify-content:space-between;flex-wrap:wrap}}
.hero h1{{margin:0;font-size:clamp(2rem,5vw,3.4rem);line-height:1.1;letter-spacing:-1px}}
.hero h1 span{{display:block;color:{'#a8d45a' if dark else '#4d7c0f'}}}.hero p{{color:{soft};max-width:480px}}
.hero i{{font-style:normal;font-size:7rem;animation:bob 4s ease-in-out infinite}}
.row{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin:8px 0 16px}}
.c{{border-radius:18px;padding:20px;background:{card};color:{ink};border:1px solid {line};
 box-shadow:0 8px 22px #14261a1a;animation:up .7s ease both;transition:transform .25s}}
.c:hover{{transform:translateY(-4px)}}.c b{{display:block;font-size:1.6rem}}.c small{{display:block;color:{soft}}}
.g{{background:#1d3a20;color:#fff}}.g small{{color:#cfe3b8}}
.v{{background:{'#17281c' if dark else '#eef6e0'}}}.p{{background:{'#152a2a' if dark else '#e6f4f1'}}}
.y{{background:{'#2a2616' if dark else '#fff5df'}}}
@keyframes up{{from{{opacity:0;transform:translateY(22px)}}}}@keyframes bob{{50%{{transform:translateY(-10px)}}}}
@media (prefers-reduced-motion:reduce){{.c,.hero i{{animation:none}}}}
</style>"""


def cards(*items):
    st.html(CSS + '<div class="row">' + "".join(
        f'<div class="c {css}">{body}</div>' for css, body in items) + "</div>")


def go(page):
    st.session_state.page = page


def chart(fig):
    fig.update_layout(height=300, margin={"l": 0, "r": 0, "t": 10, "b": 0},
                      paper_bgcolor="#131d15" if dark else "#ffffff", plot_bgcolor="#131d15" if dark else "#ffffff",
                      font_color="#f1f6ee" if dark else "#14261a",
                      legend={"orientation": "h", "y": -0.2, "title": ""},
                      xaxis_title="", yaxis_title="₹")
    st.plotly_chart(fig, config={"displayModeBar": False})


@st.cache_data(ttl=1800, show_spinner=False)
def weather(lat, lon):
    try:
        r = requests.get("https://api.open-meteo.com/v1/forecast", timeout=5,
                         params={"latitude": lat, "longitude": lon, "current": "temperature_2m"})
        r.raise_for_status()
        return r.json()["current"]["temperature_2m"]
    except (requests.RequestException, KeyError, ValueError):
        return None


st.set_page_config(page_title="Mandi Price Advisor", page_icon="🌾", layout="wide")
lang = st.session_state.get("lang", "en")
t = TEXT[lang]
w = {k: v[lang] for k, v in W.items()}
dark = st.session_state.get("dark", False)
page = st.session_state.setdefault("page", "home")
CSS = make_css(dark)
st.html(CSS)
st.html("""<style>.block-container{max-width:1250px;padding-top:1rem}
header[data-testid="stHeader"]{display:none}
.st-key-nav{border-bottom:1px solid #8883;padding-bottom:8px}
.st-key-herobtns{margin-top:-120px;padding:0 34px 50px;position:relative;z-index:5}
@media (max-width:640px){.st-key-herobtns{margin-top:-80px}}</style>""")

with st.container(horizontal=True, vertical_alignment="center", key="nav"):
    st.markdown(f"**🌿 {t['title']}**", width="content")
    for key in ("home", "dash", "trends", "compare", "insights", "about", "feedback"):
        st.button(w[key], key="nav_" + key, on_click=go, args=(key,),
                  type="secondary" if page == key else "tertiary")
    st.selectbox("Language", ["en", "hi", "mr"], key="lang", label_visibility="collapsed", width=130,
                 format_func={"en": "English", "hi": "हिंदी", "mr": "मराठी"}.get)
    st.toggle("🌙", key="dark")
    st.button(w["go"] + " →", key="nav_start", type="primary", on_click=go, args=("dash",))


def hero(line1, line2, text, art="🌾"):
    st.html(CSS + f'<div class="hero"><div><h1>{line1}<span>{line2}</span></h1><p>{text}</p></div><i>{art}</i></div>')


if page == "home":
    image = ""
    for ext, kind in (("jpg", "jpeg"), ("jpeg", "jpeg"), ("png", "png"), ("webp", "webp")):
        photo = ROOT / f"assets/hero.{ext}"
        if photo.exists():
            code = b64encode(photo.read_bytes()).decode()
            image = f'<img class="bg" alt="" src="data:image/{kind};base64,{code}">'
            break
    leaves = "".join(f'<span class="leaf" style="left:{x}%;animation-delay:{d}s">🍃</span>'
                     for x, d in ((62, 0), (76, 3), (88, 6), (96, 1.5)))
    data = pd.read_csv(ROOT / "data/clean/prices.csv", parse_dates=["date"])
    soy = data[data["crop"] == "Soyabean"].sort_values("date")
    tag = ""
    if not soy.empty:
        last = soy.iloc[-1]
        tag = (f'<div class="float">🫘 {CROPS["Soyabean"][lang]}<b>₹{last["price"]:,.0f}</b>'
               f'{escape(last["market"])} · {last["date"]:%d-%m}</div>')
    st.html(CSS + f'<div class="ph" style="min-height:600px">{image}<div class="veil"></div>{leaves}'
            f'<div class="txt" style="padding-bottom:150px"><p>🌱 {t["tagline"]}</p>'
            f'<h1>{w["h1"]}<span>{w["h2"]}</span></h1><p>{w["sub"]}</p></div>{tag}</div>')
    with st.container(horizontal=True, key="herobtns"):
        st.button(w["go"] + " →", key="hero_go", type="primary", on_click=go, args=("dash",))
        st.button(w["about"], key="hero_about", on_click=go, args=("about",))
    st.stop()

if page == "about":
    hero(w["about"], t["title"], w["mission"], "🌱")
    cards(("", "📦<b>data.gov.in</b>Agmarknet"), ("v", f"🗣️<b>3</b>English · हिंदी · मराठी"),
          ("y", f"🎯<b>{w['advice']}</b>{t['honest']}"))
    path = ROOT / "data/accuracy.csv"
    if path.exists():
        cards(*[("", f"{CROPS[r.crop][lang]}<small>{t['hint_col']}</small><b>{r.hint_right}%</b>"
                     f"<small>{t['always_col']}: {r.always_sell_right}%</small>")
                for r in pd.read_csv(path).itertuples()])
    st.stop()

if page == "feedback":
    st.header(w["feedback"])
    face = st.feedback("faces")
    note = st.text_area(w["comment"], max_chars=300)
    if st.button(w["send"], type="primary"):
        if face is None:
            st.warning(w["rate"])
        else:
            path = ROOT / "data/feedback.csv"
            if note.startswith(("=", "+", "-", "@")):
                note = "'" + note  # stops spreadsheet formulas
            row = pd.DataFrame([{"date": date.today(), "rating": face + 1, "comment": note}])
            row.to_csv(path, mode="a", header=not path.exists(), index=False)
            go("thanks")
            st.rerun()
    st.stop()

if page == "thanks":
    st.balloons()
    hero("✅", w["thanks"], t["tagline"], "🏡")
    st.button(w["dash"] + " →", type="primary", on_click=go, args=("dash",))
    st.stop()

prices = pd.read_csv(ROOT / "data/clean/prices.csv", parse_dates=["date"])
crops = sorted(prices["crop"].unique())
left, right = st.columns(2)
saved = st.session_state.get("saved_crop", "Soyabean")
crop = left.selectbox(t["crop"], crops, index=crops.index(saved) if saved in crops else 0,
                      format_func=lambda c: f"{ICONS.get(c, '')} {CROPS[c][lang]}")
of_crop = prices[prices["crop"] == crop]
cutoff = of_crop["date"].max() - pd.Timedelta(days=14)
info = of_crop.groupby("market")["date"].agg(["count", "max"])
markets = list(info[(info["count"] >= 30) & (info["max"] >= cutoff)]
               .sort_values("count", ascending=False).index)
if not markets:
    st.info(t["no_market"])
    st.stop()
chosen = st.session_state.get("saved_market")
market = right.selectbox(t["market"], markets,
                         index=markets.index(chosen) if chosen in markets else 0)
st.session_state.saved_crop, st.session_state.saved_market = crop, market

series = of_crop[of_crop["market"] == market].groupby("date")["price"].median().sort_index()
price, day = series.iloc[-1], series.index[-1]
month = series[series.index > day - pd.Timedelta(days=30)]
before = series[series.index <= day - pd.Timedelta(days=7)]
change = ""
if not before.empty:
    pct = price / before.iloc[-1] - 1
    change = f"{'▲' if pct >= 0 else '▼'} {abs(pct):.1%} {t['week']}"

places = pd.read_csv(ROOT / "markets.csv").set_index("market")
near = pd.DataFrame()
if market in places.index:
    latest = of_crop.sort_values("date").groupby("market").tail(1).set_index("market")
    near = latest[(latest["date"] >= cutoff) & (latest.index != market)].join(places, how="inner")
    lat1, lon1 = np.radians(places.loc[market, ["lat", "lon"]].astype(float))
    lat2, lon2 = np.radians(near["lat"]), np.radians(near["lon"])
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    near = near.assign(km=12742 * np.arcsin(np.sqrt(a))).nsmallest(3, "km")
warning = None
if not near.empty:
    gap = price / near["price"].median() - 1
    if abs(gap) > 0.10:
        warning = t["unusual_low" if gap < 0 else "unusual_high"].format(market=market, gap=f"{abs(gap):.0%}")


def recommendation():
    path = ROOT / "data/accuracy.csv"
    scores = pd.read_csv(path).set_index("crop") if path.exists() else None
    if scores is None or crop not in scores.index:
        st.info(t["run_forecast"])
        return
    score = scores.loc[crop]
    expected = expected_change(series, score["method"])
    if expected is None:
        st.info(t["thin"])
        return
    text = (t["wait_" + score["method"]] if expected > score["trigger"]
            else t["sell"].format(rise=f"{RISE:.0%}"))
    head, _, reason = text[2:].partition("**")
    note = t["score"].format(hint=f"{score['hint_right']:.0f}", always=f"{score['always_sell_right']:.0f}")
    extra = t["tomato"] if crop == "Tomato" else ""
    cards(("y", f"🌿 {w['advice']}<b>{head.strip('.।')}</b>{reason} {extra}<small>{note}</small>"))


if warning:
    st.warning(warning)

if page == "dash":
    st.header(w["welcome"])
    cards(("g", f"<b>₹{price:,.0f}</b>{t['axis']}<small>{change}</small><small>{day:%d-%m-%Y}</small>"),
          ("v", f"{ICONS.get(crop, '')}<b>{CROPS[crop][lang]}</b>{t['crop']}"),
          ("p", f"📍<b>{escape(market)}</b>{t['market']}"))
    one, two = st.columns([2, 1])
    with one:
        chart(px.area(month.rename(t["daily"]).to_frame(), color_discrete_sequence=["#7cb342"]))
    with two:
        recommendation()
elif page == "trends":
    st.header(w["trends"])
    chart(px.line(pd.DataFrame({t["daily"]: series, t["avg7"]: series.rolling("7D").mean(),
                                t["avg30"]: series.rolling("30D").mean()}),
                  color_discrete_sequence=["#94a3b8", "#7cb342", "#f59e0b"]))
    recommendation()
    st.subheader(w["history"])
    span = st.radio("range", [7, 30, 90], index=1, horizontal=True, label_visibility="collapsed",
                    format_func=lambda d: f"{d} {w['days']}")
    part = series[series.index > day - pd.Timedelta(days=span)]
    cards(("", f"x̄<b>₹{part.mean():,.0f}</b>"), ("v", f"▲<b>₹{part.max():,.0f}</b>"),
          ("p", f"▼<b>₹{part.min():,.0f}</b>"))
    chart(px.area(part.rename(t["daily"]).to_frame(), color_discrete_sequence=["#7cb342"]))
    st.download_button("⬇ " + w["save"], part.rename("price").to_csv(), f"{crop}_{span}days.csv", "text/csv")
elif page == "compare":
    st.header(w["compare"])
    if near.empty:
        st.info(t["no_other"])
    else:
        names = [market] + list(near.index)
        recent = of_crop[of_crop["market"].isin(names) & (of_crop["date"] > day - pd.Timedelta(days=7))]
        recent = recent.sort_values("date").assign(day=lambda d: d["date"].dt.strftime("%d-%m"))
        chart(px.bar(recent, x="day", y="price", color="market", barmode="group",
                     color_discrete_sequence=["#7cb342", "#f48fb1", "#9575cd", "#f59e0b"]))
        cards(("g", f"{escape(market)}<b>₹{price:,.0f}</b><small>{day:%d-%m}</small>"),
              *[(css, f"{escape(n)}<b>₹{r['price']:,.0f}</b><small>{r['km']:.0f} km · {r['date']:%d-%m}</small>")
                for css, (n, r) in zip(["p", "v", "y"], near.iterrows())])
        st.caption(t["distance_note"])
else:
    st.header(w["insights"])
    temp = weather(*places.loc[market, ["lat", "lon"]].astype(float)) if market in places.index else None
    items = [("", f"📊 {w['range']}<b>₹{month.min():,.0f} – ₹{month.max():,.0f}</b>"),
             ("v", f"〰️ {t['avg30']}<b>₹{month.mean():,.0f}</b>"),
             ("p", f"📅 {day:%d-%m-%Y}<b>₹{price:,.0f}</b>{change}")]
    if temp is not None:
        items.append(("y", f"⛅<b>{temp:.0f}°C</b>{w['weather']}<small>Open-Meteo</small>"))
    cards(*items)
