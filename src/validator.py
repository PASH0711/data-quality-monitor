import pandas as pd
import numpy as np
from datetime import datetime
import os

EXPECTED_COLUMNS = {"date", "ticker", "open", "high", "low", "close", "volume"}
STALE_DAYS = 3
OUTLIER_PCT = 0.15

def check_schema(df):
    findings = []
    missing_cols = EXPECTED_COLUMNS - set(df.columns)
    for col in missing_cols:
        findings.append({"rule": "schema_drift", "ticker": "ALL", "date": "N/A", "detail": f"missing column: '{col}'"})
    extra_cols = set(df.columns) - EXPECTED_COLUMNS
    for col in extra_cols:
        findings.append({"rule": "schema_drift", "ticker": "ALL", "date": "N/A", "detail": f"unexpected column: '{col}'"})
    return findings

def check_missing(df):
    findings = []
    for col in ["open", "high", "low", "close", "volume"]:
        if col not in df.columns:
            continue
        nulls = df[df[col].isnull()]
        for _, row in nulls.iterrows():
            findings.append({"rule": "missing_field", "ticker": row["ticker"], "date": row["date"], "detail": f"'{col}' is null"})
    return findings

def check_duplicates(df):
    findings = []
    dupes = df[df.duplicated(subset=["ticker", "date"], keep=False)]
    seen = set()
    for _, row in dupes.iterrows():
        key = (row["ticker"], str(row["date"]))
        if key not in seen:
            findings.append({"rule": "duplicate", "ticker": row["ticker"], "date": row["date"], "detail": "ticker+date appears more than once"})
            seen.add(key)
    return findings

def check_stale(df, n_days=STALE_DAYS):
    findings = []
    df = df.sort_values(["ticker", "date"])
    for ticker, group in df.groupby("ticker"):
        closes = group["close"].dropna().values
        dates = group["date"].values
        for i in range(n_days - 1, len(closes)):
            window = closes[i - (n_days - 1):i + 1]
            if len(set(window)) == 1:
                findings.append({"rule": "stale_price", "ticker": ticker, "date": dates[i], "detail": f"close unchanged at {closes[i]:.4f} for {n_days} days"})
    return findings

def check_outliers(df, threshold=OUTLIER_PCT):
    findings = []
    df = df.sort_values(["ticker", "date"])
    for ticker, group in df.groupby("ticker"):
        group = group.dropna(subset=["close"])
        pct_changes = group["close"].pct_change().abs()
        outlier_rows = group[pct_changes > threshold]
        for _, row in outlier_rows.iterrows():
            idx = group.index.get_loc(row.name)
            prev_close = group["close"].iloc[idx - 1]
            findings.append({"rule": "outlier", "ticker": ticker, "date": row["date"], "detail": f"move > {threshold*100:.0f}%: {prev_close:.2f} -> {row['close']:.2f}"})
    return findings

def run_all_checks(df):
    all_findings = []
    all_findings += check_schema(df)
    all_findings += check_missing(df)
    all_findings += check_duplicates(df)
    all_findings += check_stale(df)
    all_findings += check_outliers(df)
    return pd.DataFrame(all_findings) if all_findings else pd.DataFrame(columns=["rule","ticker","date","detail"])

def write_log(findings, log_dir="logs"):
    os.makedirs(log_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = f"{log_dir}/validation_{ts}.csv"
    findings.to_csv(path, index=False)
    return path

if __name__ == "__main__":
    df = pd.read_csv("output/price_feed_dirty.csv")
    print(f"Loaded {len(df)} rows across {df['ticker'].nunique()} tickers")
    findings = run_all_checks(df)
    rules_failed = findings["rule"].nunique() if len(findings) else 0
    rows_flagged = len(findings)
    log_path = write_log(findings)
    print(f"\n{rules_failed} rules failed · {rows_flagged} rows flagged")
    print(f"Log saved to {log_path}")
    print()
    print("Findings by rule:")
    print(findings["rule"].value_counts().to_string())
    print()
    print(findings.to_string(index=False))