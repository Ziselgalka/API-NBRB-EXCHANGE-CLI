# NBRB Exchange Rates CLI

Console client for the public API of the National Bank of the Republic of Belarus (NBRB).
Shows the official BYN exchange rate of a chosen currency for a chosen period,
with daily changes and a short summary.

## Features

- Currency lookup by code (USD, EUR, RUB, ...)
- Date interval input with validation
- Table with the daily rate and its change (absolute and percent)
- Summary: start/end rate, min, max, average, spread
- Long periods are split into several requests automatically
- Rates before the 2000 and 2016 redenominations are converted to current BYN
- Handles network errors, server errors, timeouts and unexpected response formats

## Data source

NBRB API: https://api.nbrb.by/exrates (no API key required)

- `/currencies` - list of currencies
- `/rates/dynamics/{cur_id}` - rates for a period

## Requirements

Python 3.10+ (the code uses `match`) and `requests`.

## Installation and run

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python main.py

## Known limitations

- No caching: every query goes to the API
- `Cur_Scale` is not taken into account: rates are shown as returned by the API
- Currencies with monthly rates are not handled separately
- Data before 1995-03-29 is not requested
