# Mandi Price Advisor: what works so far

**Live app:** https://mandi-advisor.streamlit.app

## One full user journey

1. Open the app and choose English or मराठी.
2. Choose a crop (for example, Soyabean) and a market (for example, Barshi).
3. Read the latest price and the 7-day "sell now or wait" hint with its reason.
4. See the price chart with 7-day and 30-day averages.
5. Compare the 3 nearest markets.

## What works

| Feature | Status |
|---|---|
| Price download from data.gov.in for onion, tomato and soyabean | Working |
| Data cleaning, including joining different market spellings | Working |
| Price chart with 7-day and 30-day averages | Working |
| Comparison of 3 nearest markets | Working |
| Sell or wait hint with a one-line reason | Working, experimental |
| Warning when a price differs a lot from nearby markets | Working |
| English and Marathi screen text | Working |
| Hosted online, checked on a phone | Working |

## Accuracy of the hint (last 90 days of data)

| Crop | Hint right | Always selling at once right |
|---|---|---|
| Onion | 78% | 83% |
| Soyabean | 77% | 77% |
| Tomato | 63% | 63% |

The hint does not yet do better than selling immediately.

## What is still left

- Talk to 2 farmers or traders and use their feedback
- Get the Marathi wording checked
- Check the market locations used for distances
- Add tests for cleaning, distance and hint rules
- Record the 2-minute demo video
- Prices in the online app do not update automatically
