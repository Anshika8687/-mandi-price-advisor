# 🌾 Mandi Price Advisor

A website that helps farmers read mandi prices: see the trend, compare nearby markets and get a simple “sell now or wait” hint, in English, Hindi or Marathi.

**Live website:** https://mandi-advisor.streamlit.app

## Problem

Many small farmers sell on the day they harvest because they cannot tell where prices are heading. Open government price data exists, but raw tables are hard to read.

## Pages

| Page | What you can do |
|---|---|
| Home | Landing page with a photo banner |
| Dashboard | Latest price, weekly change, 30-day chart and sell or wait hint |
| Price trends | Daily price with 7-day and 30-day averages; 7, 30 or 90 day history; data download |
| Market comparison | The selected market and its 3 nearest markets |
| Insights | 30-day range, 30-day average and current temperature |
| About | Data source and accuracy results |
| Feedback | Rate the website and leave a comment |

Also included: a top navigation bar, three languages, light and dark mode, and a warning when a price differs by more than 10% from nearby markets.

## Data

- **Source:** data.gov.in, “Variety-wise Daily Market Prices Data of Commodity” (Agmarknet)
- **Crops:** onion, tomato, soyabean
- **Districts:** Pune, Nashik, Ahmednagar, Solapur, Satara
- **Period:** up to 400 days, latest price dated 28 December 2026
- **Unit:** modal price in rupees per quintal

The website uses a saved copy of the data and does not update by itself.

### Cleaning

- Invalid dates, invalid prices and duplicates are removed.
- The most frequently reported variety of each crop is kept.
- Different spellings of a market name are joined. Treating `SHRI.SIDDHESHWAR` as Solapur and `Pimpalgaon` as Pimpalgaon Baswant are assumptions.
- Markets need at least 30 days of data and a price from the last 14 days of that crop to be listed.

## Sell or wait hint

The app estimates the 7-day change from past prices, using either a move back towards the 30-day average or the recent trend. It says “wait” only if the estimate passes a level chosen from older data.

## Accuracy check

Tested on the last 90 days of data. “Wait” is counted as correct if the price later rose by more than 5%.

| Crop | Hint right | Always selling at once right |
|---|---|---|
| Onion | 78% | 83% |
| Soyabean | 77% | 77% |
| Tomato | 63% | 63% |

**The hint did not do better than selling immediately for any crop.** Treat it as experimental. The rule was revised once after the first test results were seen, so these scores may be slightly optimistic.

## Tech stack

| Tool | Use |
|---|---|
| Python, pandas, NumPy | Cleaning and calculations |
| Streamlit, HTML, CSS | Website |
| Plotly | Charts |
| Open-Meteo | Current temperature (not used in the hint) |
| GitHub, Streamlit Community Cloud | Code and hosting |

## Project structure

```
app.py           website pages and design
strings.py       text in three languages
markets.csv      approximate market locations
src/fetch.py     downloads prices
src/clean.py     cleans prices
src/forecast.py  hint rules and accuracy check
data/            cleaned prices and accuracy results
docs/            project documents
assets/          optional banner photo (hero.jpg)
```

## Run on Windows

```
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```

To refresh the data, put your data.gov.in API key in `api_key.txt` (never upload it), then run:

```
.venv\Scripts\python src/fetch.py
.venv\Scripts\python src/clean.py
.venv\Scripts\python src/forecast.py
```

## Limitations

- Past prices alone do not capture weather, arrivals or policy changes.
- Distances are straight lines between approximate locations, not road distances.
- Transport, storage and spoilage costs are not calculated.
- Feedback is saved on the server and can be lost when the app restarts.
- Hindi and Marathi wording still needs checking by a native reader.

## Future improvements

- Use rainfall and arrival quantities in the forecast
- Update prices automatically each day
- Add automated tests
  
