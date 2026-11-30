"""
Before ChatGPT — Step 1: collect NVDA daily prices.

Window : NVDA IPO (1999-01-22) -> ChatGPT public release (2022-11-30)
Source : Yahoo Finance via `yfinance` (no API key needed)
Output : before_gpt/data/NVDA_IPO_to_ChatGPT.csv  (+ .xlsx)

Run:
    python before_gpt/01_collect_daily_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

# ── 1. Analysis window ───────────────────────────────────────────────────────
TICKER = "NVDA"
IPO_DATE = "1999-01-22"       # NVDA's first trading day on NASDAQ
CHATGPT_DATE = "2022-11-30"   # ChatGPT public release
END_DATE = "2022-12-01"       # yfinance 'end' is EXCLUSIVE -> includes 2022-11-30

DATA_DIR = Path(__file__).resolve().parent / "data"
CSV_PATH = DATA_DIR / "NVDA_IPO_to_ChatGPT.csv"
EXCEL_PATH = DATA_DIR / "NVDA_IPO_to_ChatGPT.xlsx"


def download_daily(ticker: str, start: str, end: str) -> pd.DataFrame:
    """Download daily OHLCV. auto_adjust=False keeps both Close and Adj Close."""
    df = yf.download(ticker, start=start, end=end, interval="1d",
                     auto_adjust=False, progress=False)
    # Newer yfinance versions return MultiIndex columns -> flatten them
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    return df.reset_index()


def add_features(df: pd.DataFrame, chatgpt_date: str) -> pd.DataFrame:
    """Return, moving-average and volatility features used in the analysis."""
    df["Daily_Return"] = df["Adj Close"].pct_change()
    df["Log_Return"] = np.log(df["Adj Close"] / df["Adj Close"].shift(1))
    df["MA_20"] = df["Adj Close"].rolling(20).mean()
    df["MA_50"] = df["Adj Close"].rolling(50).mean()
    df["MA_200"] = df["Adj Close"].rolling(200).mean()
    df["Volatility_20d"] = df["Daily_Return"].rolling(20).std()
    # Every row here is "Before" by design; the column makes it easy to
    # concatenate with the after-ChatGPT file later.
    df["Period"] = np.where(pd.to_datetime(df["Date"]) >= pd.Timestamp(chatgpt_date),
                            "After", "Before")
    return df


def main() -> None:
    df = download_daily(TICKER, IPO_DATE, END_DATE)
    if df.empty:
        raise SystemExit("No data returned from Yahoo Finance.")
    df = add_features(df, CHATGPT_DATE)

    print(f"Rows: {len(df)}")
    print(f"Date range: {df['Date'].min().date()} -> {df['Date'].max().date()}")
    print(df.head())

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(CSV_PATH, index=False)
    df.to_excel(EXCEL_PATH, index=False, sheet_name="NVDA_Before_ChatGPT")
    print(f"\nSaved:\n  {CSV_PATH}\n  {EXCEL_PATH}")


if __name__ == "__main__":
    main()
