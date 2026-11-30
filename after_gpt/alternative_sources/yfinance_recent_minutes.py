"""
Alternative source 1 — Yahoo Finance 1-minute bars (free, no key).

Limitation: Yahoo only serves 1-minute data for roughly the last 7 days
(intraday < 60 days), so it CANNOT reach back to Nov 2022. It was used to test
the minute-level feature pipeline before switching to Twelve Data.

Output: after_gpt/data/alternative_sources/NVDA_1m_recent.csv

Run:
    python after_gpt/alternative_sources/yfinance_recent_minutes.py
"""

import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import DATA_DIR, SYMBOL, TIMEZONE  # noqa: E402

INTERVAL = "1m"      # try "5m" (60 days) or "1h" (~730 days) to reach further back
DAYS_BACK = 7        # 1m: max 7 days per request
OUT_DIR = DATA_DIR / "alternative_sources"


def fetch_chunks(days_back: int, chunk: int = 7) -> pd.DataFrame:
    """Pull intraday data in <= 7-day chunks (Yahoo's per-request 1m limit)."""
    frames, end = [], datetime.now()
    start_limit = end - timedelta(days=days_back)
    while end > start_limit:
        start = max(end - timedelta(days=chunk), start_limit)
        part = yf.download(SYMBOL, start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"),
                           interval=INTERVAL, auto_adjust=False, progress=False)
        if not part.empty:
            frames.append(part)
        end = start
    if not frames:
        return pd.DataFrame()
    out = pd.concat(frames)
    return out[~out.index.duplicated(keep="first")].sort_index()


def main() -> None:
    df = fetch_chunks(DAYS_BACK)
    if df.empty:
        raise SystemExit("No data returned — window likely outside Yahoo's intraday limit.")
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.reset_index()

    # yfinance intraday timestamps are tz-aware; Excel can't store those.
    # Convert to NASDAQ market time and drop the tz label (keeps wall-clock values).
    dt_col = "Datetime" if "Datetime" in df.columns else "Date"
    if getattr(df[dt_col].dtype, "tz", None) is not None:
        df[dt_col] = df[dt_col].dt.tz_convert(TIMEZONE).dt.tz_localize(None)
    df = df.rename(columns={dt_col: "Datetime"})

    df["Return"] = df["Close"].pct_change()
    df["Log_Return"] = np.log(df["Close"] / df["Close"].shift(1))
    df["MA_20"] = df["Close"].rolling(20).mean()     # 20-MINUTE moving average
    df["MA_50"] = df["Close"].rolling(50).mean()     # 50-MINUTE moving average
    df["Volatility_20"] = df["Return"].rolling(20).std()
    df["Period"] = "After"

    print(f"Rows: {len(df)} | {df['Datetime'].min()} -> {df['Datetime'].max()}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"NVDA_{INTERVAL}_recent.csv"
    df.to_csv(path, index=False)
    print(f"Saved: {path}")


if __name__ == "__main__":
    main()
