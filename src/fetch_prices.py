import yfinance as yf
import pandas as pd

TICKERS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA",
    "TSLA", "META", "JPM", "V", "JNJ",
    "WMT", "PG", "XOM", "DIS", "NFLX",
    "SPY", "QQQ", "GLD", "KO", "PFE",
]

def fetch_price_feed(tickers, period="30d"):
    """Pull 30 days of daily OHLCV data and reshape to one row per (date, ticker)."""
    print(f"Fetching {len(tickers)} tickers for {period}...")
    raw = yf.download(tickers, period=period, interval="1d", group_by="ticker", progress=False)

    rows = []
    for ticker in tickers:
        df = raw[ticker][["Open", "High", "Low", "Close", "Volume"]].copy()
        df["ticker"] = ticker
        df["date"] = df.index.date
        df = df.reset_index(drop=True)
        rows.append(df)

    feed = pd.concat(rows, ignore_index=True)
    feed = feed.dropna(subset=["Close"])
    feed = feed.rename(columns={"Open":"open","High":"high","Low":"low","Close":"close","Volume":"volume"})
    feed = feed[["date","ticker","open","high","low","close","volume"]]
    return feed

if __name__ == "__main__":
    feed = fetch_price_feed(TICKERS)
    feed.to_csv("output/price_feed.csv", index=False)
    print(f"Saved {len(feed)} rows to output/price_feed.csv")
    print(f"Date range: {feed['date'].min()} to {feed['date'].max()}")
    print(f"Tickers: {feed['ticker'].nunique()}")