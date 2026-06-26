# Data-Quality / Exception-Monitoring Tool

A pre-market data integrity checker that ingests a daily price feed and runs five validation rules, logging every failure with ticker, date, and detail.

## What it does

Runs five validation rules against a price feed CSV:

| Rule | What it catches |
|---|---|
| `missing_field` | Null close, open, high, low, or volume |
| `duplicate` | Same ticker + date appearing more than once |
| `stale_price` | Close price unchanged for 3+ consecutive days |
| `outlier` | Day-over-day move exceeding 15% threshold |
| `schema_drift` | Missing or unexpected columns in the feed |

## How to run

```bash
# Pull fresh price data
python src/fetch_prices.py

# Inject test problems (for validation testing)
python src/inject_problems.py

# Run the validator
python src/validator.py
```

## Sample output
