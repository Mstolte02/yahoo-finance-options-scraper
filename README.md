# Yahoo Finance Options Scraper

A Python toolkit for pulling live options chain data and historical stock prices via `yfinance`, with put-call parity analysis and Excel export.

## Overview

Two standalone tools plus a Jupyter notebook that walks through both workflows with a put-call parity visualization:

**`options_scraper.py` — Options Chain Scraper:** Fetches calls and puts for up to 10 expiration dates for any ticker. Computes put-call parity metrics (`PV(EX)`, `C + PV(EX) - S`, deviation from put price) and exports a formatted Excel workbook with separate tabs for Summary, Calls, and Puts.

**`historical_scraper.py` — Historical Price Fetcher:** Interactive CLI tool that prompts for a ticker symbol and downloads the full monthly price history as a CSV via `yfinance`.

**`finance.ipynb` — Notebook:** Combines both tools in a single walkthrough using DKNG (DraftKings) as a worked example. Includes a linear regression scatter plot of call option "Difference from Put" vs. Last Price, with R² annotation.

## Key Features

- Fetches live options chains directly from Yahoo Finance (no API key required)
- Computes put-call parity components:
  - `PV(EX)` = present value of strike price using continuous discounting
  - `C + PV(EX) - S` = left-hand side of put-call parity equation
  - `Difference from Put` = deviation from theoretical parity
- Formatted Excel output with bold headers, number/percent/integer formatting per column
- Configurable risk-free rate (default: 4.53%)
- Configurable number of expiration dates to fetch (default: 10)

## Usage

### Options Chain (CLI)

```python
from options_scraper import format_excel_options_chain

# Default: DKNG
format_excel_options_chain()

# Any ticker
format_excel_options_chain('AAPL')
```

Outputs `{ticker}_options.xlsx` (currently hardcoded as `dkng_options.xlsx` — update the `ExcelWriter` path in `options_scraper.py` to parameterize).

### Historical Data (CLI)

```bash
python historical_scraper.py
# Prompts: Enter the stock ticker symbol (e.g., DKNG):
# Outputs: {TICKER}_historical_data.csv
```

### Notebook

Open `finance.ipynb` and run all cells. The notebook uses DKNG as a worked example throughout.

## Dependencies

No API key required. All data is fetched live from Yahoo Finance via the `yfinance` library.

```bash
pip install -r requirements.txt
```

## Put-Call Parity

The core financial concept behind the options analysis:

$$C + PV(EX) - S = P$$

Where:
- `C` = call option price
- `PV(EX)` = present value of strike (exercise) price: `K · e^{-rT}`
- `S` = current stock price
- `P` = put option price at the same strike and expiration

Deviations from zero indicate mispricing relative to put-call parity — useful for identifying potential arbitrage or data anomalies.

## Notes

- `risk_free_rate` defaults to `0.0453` (4.53%) — update this in `options_scraper.py` to reflect current rates
- The scraper fetches the first 10 expiration dates; adjust `ticker.options[:10]` to change this
- Output files are written to the current working directory
