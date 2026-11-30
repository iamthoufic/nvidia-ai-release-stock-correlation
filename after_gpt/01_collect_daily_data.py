"""
After ChatGPT — Step 1: collect NVDA daily prices.

Window : ChatGPT release (2022-11-30) -> 2026-05-31
Source : Yahoo Finance via `yfinance` (no API key needed)
Output : after_gpt/data/NVDA_ChatGPT_to_May2026.csv  (+ .xlsx)

Uses exactly the same feature set as before_gpt/01_collect_daily_data.py so
the two periods can be compared / concatenated directly.

Run:
    python after_gpt/01_collect_daily_data.py
"""

import numpy as np
import pandas as pd
import yfinance as yf

from config import CHATGPT_DATE, DAILY_CSV, DATA_DIR, SYMBOL

END_EXCLUSIVE = "2026-06-01"   # yfinance 'end' is exclusive -> includes 2026-05-31


def main() -> None:
    df = yf.download(SYMBOL, start=CHATGPT_DATE, end=END_EXCLUSIVE, interval="1d",
                     auto_adjust=False, progress=False)
    if df.empty:
        raise SystemExit("No data returned from Yahoo Finance.")
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.reset_index()

    # Same features as the "before" file
    df["Daily_Return"] = df["Adj Close"].pct_change()
    df["Log_Return"] = np.log(df["Adj Close"] / df["Adj Close"].shift(1))
    df["MA_20"] = df["Adj Close"].rolling(20).mean()
    df["MA_50"] = df["Adj Close"].rolling(50).mean()
    df["MA_200"] = df["Adj Close"].rolling(200).mean()
    df["Volatility_20d"] = df["Daily_Return"].rolling(20).std()
    df["Period"] = np.where(pd.to_datetime(df["Date"]) >= pd.Timestamp(CHATGPT_DATE),
                            "After", "Before")

    print(f"Rows: {len(df)}")
    print(f"Date range: {df['Date'].min().date()} -> {df['Date'].max().date()}")
    print(df.head())
    print(df.tail())

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(DAILY_CSV, index=False)
    excel_path = DAILY_CSV.with_suffix(".xlsx")
    df.to_excel(excel_path, index=False, sheet_name="NVDA_After_ChatGPT")
    print(f"\nSaved:\n  {DAILY_CSV}\n  {excel_path}")


if __name__ == "__main__":
    main()
