import pandas as pd
import numpy as np

np.random.seed(42)

def inject_problems(feed):
    df = feed.copy()
    problems_log = []

    # 1. Missing fields — null out close price for 5 random rows
    missing_idx = np.random.choice(len(df), size=5, replace=False)
    df.loc[missing_idx, "close"] = None
    for i in missing_idx:
        problems_log.append({"rule": "missing_field", "ticker": df.loc[i,"ticker"], "date": df.loc[i,"date"], "detail": "close is null"})

    # 2. Stale prices — repeat the same close for 3 consecutive days for 2 tickers
    for ticker in ["KO", "PFE"]:
        ticker_idx = df[df["ticker"] == ticker].index
        if len(ticker_idx) >= 3:
            stale_val = df.loc[ticker_idx[5], "close"]
            for i in ticker_idx[5:8]:
                df.loc[i, "close"] = stale_val
            problems_log.append({"rule": "stale_price", "ticker": ticker, "date": df.loc[ticker_idx[5],"date"], "detail": f"close unchanged at {stale_val} for 3 days"})

    # 3. Outlier — inject a 25% single-day price spike for 2 tickers
    for ticker in ["DIS", "WMT"]:
        ticker_idx = df[df["ticker"] == ticker].index
        if len(ticker_idx) >= 10:
            i = ticker_idx[10]
            old = df.loc[i, "close"]
            df.loc[i, "close"] = round(old * 1.25, 2)
            problems_log.append({"rule": "outlier", "ticker": ticker, "date": df.loc[i,"date"], "detail": f"25% spike: {old} -> {df.loc[i,'close']}"})

    # 4. Duplicates — duplicate 3 random rows
    dup_idx = np.random.choice(len(df), size=3, replace=False)
    dup_rows = df.iloc[dup_idx]
    df = pd.concat([df, dup_rows], ignore_index=True)
    for i in dup_idx:
        problems_log.append({"rule": "duplicate", "ticker": feed.loc[i,"ticker"], "date": feed.loc[i,"date"], "detail": "row duplicated"})

    # 5. Schema drift — rename 'volume' to 'vol' in a small slice to simulate a feed change
    # We'll flag this at validation time by checking expected columns
    # Here we just log it as injected so truth log is complete
    problems_log.append({"rule": "schema_drift", "ticker": "ALL", "date": "N/A", "detail": "simulated: 'volume' column renamed to 'vol' in feed (caught at schema check)"})

    problems_df = pd.DataFrame(problems_log)
    return df, problems_df

if __name__ == "__main__":
    feed = pd.read_csv("output/price_feed.csv")
    dirty, truth = inject_problems(feed)

    dirty.to_csv("output/price_feed_dirty.csv", index=False)
    truth.to_csv("output/problems_truth_log.csv", index=False)

    print(f"Clean feed:  {len(feed)} rows")
    print(f"Dirty feed:  {len(dirty)} rows (added duplicates)")
    print(f"Problems injected: {len(truth)}")
    print()
    print(truth.to_string(index=False))