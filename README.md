# Mandi Price Advisor

Shows mandi price trends, compares nearby markets and gives a 7-day “sell now or wait” hint, in English and Marathi.

**Live app:** https://mandi-advisor.streamlit.app

## Who it is for

Small farmers and local traders in Maharashtra with a basic smartphone.

## Features

- Daily price with 7-day and 30-day averages
- The 3 nearest markets with a recent price for the same crop
- A sell-or-wait hint with a one-line reason
- A warning when a price is very different from nearby markets
- English and Marathi

## Data

- Source: data.gov.in, “Variety-wise Daily Market Prices Data of Commodity” (Agmarknet)
- Crops: onion, tomato, soyabean
- Districts: Pune, Nashik, Ahmednagar, Solapur, Satara
- Up to 400 days of history, latest price dated 28 December 2026
- Prices are modal prices in rupees per quintal

The online app uses a saved copy of the data and does not update by itself.

### Cleaning

- Invalid dates, invalid prices and duplicates are removed.
- Only the most frequently reported variety of each crop is kept.
- Different spellings of a market name are joined. `SHRI.SIDDHESHWAR` is treated as Solapur and `Pimpalgaon` as Pimpalgaon Baswant. These two are assumptions.

## How the hint works

The app estimates the 7-day change from past prices (a move back towards the 30-day average, or the recent trend). It says “wait” only if the estimate passes a level chosen from older data. “Wait” counts as correct if the price later rose by more than 5%.

## Accuracy on the last 90 days of data

| Crop | Hint right | Always selling at once right |
|---|---|---|
| Onion | 78% | 83% |
| Soyabean | 77% | 77% |
| Tomato | 63% | 63% |

**The hint did not do better than selling immediately for any crop.** Treat it as experimental. The rule was revised once after the first test results were seen, so these scores may be slightly optimistic.

## Limitations

- Past prices alone do not capture weather, arrivals or policy changes.
- Some markets report irregularly and are hidden from the list.
- Distances are straight lines between approximate locations, not road distances.
- Transport, storage and spoilage costs are not calculated.

## Run it on your computer (Windows)

```
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```

To refresh the data, put your data.gov.in API key in `api_key.txt` (never upload this file), then run:

```
.venv\Scripts\python src/fetch.py
.venv\Scripts\python src/clean.py
.venv\Scripts\python src/forecast.py
```

## Future improvements

- Use rainfall and arrival quantities in the forecast
- Update prices automatically each day
- Add Hindi
