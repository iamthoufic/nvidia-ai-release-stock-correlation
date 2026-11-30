"""
After ChatGPT — Step 2: collect NVDA 1-minute bars (2022-11-30 -> 2026-05-30).

Source : Twelve Data time_series API (free tier works; key from env var TWELVE_DATA_API_KEY)
Output : after_gpt/data/minute/NVDA_minute_data.csv

How it works
    * The window is split into 8-day batches (~3,120 minute bars each, under the
      5,000-rows-per-call cap of the free tier).
    * Each batch is cached as JSON in data/minute/parts/, so the script can be
      stopped and re-run: already-downloaded batches are loaded from disk.
    * Calls are spaced to stay under the free tier's 8 calls/minute limit.
    * The merged data is type-converted, de-duplicated, sorted and validated.

Run:
    set TWELVE_DATA_API_KEY=...   (PowerShell: $env:TWELVE_DATA_API_KEY="...")
    python after_gpt/02_collect_minute_data.py
"""

import json
import math
import time
from datetime import datetime, timedelta

import pandas as pd
import requests
from tqdm import tqdm

from config import (CHATGPT_DATE, END_DATE, EXCHANGE, MINUTE_CSV, PARTS_DIR,
                    SYMBOL, TIMEZONE, get_api_key)

BASE_URL = "https://api.twelvedata.com/time_series"
INTERVAL = "1min"
WINDOW_DAYS = 8               # ~8 trading days per batch, safely under 5,000 rows
CALLS_PER_MINUTE = 7          # stay safely under the 8/min free-tier limit
SLEEP_BETWEEN = 60 / CALLS_PER_MINUTE
PRICE_COLS = ["open", "high", "low", "close", "volume"]


def build_date_windows(start: str, end: str, window_days: int = WINDOW_DAYS):
    """Split the full date range into small (start, end) windows."""
    windows = []
    current = datetime.strptime(start, "%Y-%m-%d")
    end_dt = datetime.strptime(end, "%Y-%m-%d")
    while current <= end_dt:
        window_end = min(current + timedelta(days=window_days - 1), end_dt)
        windows.append((current.strftime("%Y-%m-%d"), window_end.strftime("%Y-%m-%d")))
        current = window_end + timedelta(days=1)
    return windows


def fetch_window(api_key: str, start: str, end: str, max_retries: int = 3) -> list:
    """Fetch one date window with retry on rate limits / network errors."""
    params = {
        "symbol": SYMBOL,
        "interval": INTERVAL,
        "start_date": f"{start} 09:30:00",
        "end_date": f"{end} 16:00:00",
        "outputsize": 5000,
        "timezone": TIMEZONE,
        "apikey": api_key,
        "format": "JSON",
    }
    for attempt in range(1, max_retries + 1):
        try:
            data = requests.get(BASE_URL, params=params, timeout=30).json()
            if data.get("status") == "error":
                code, msg = data.get("code", "?"), data.get("message", "Unknown error")
                if code == 429:   # rate limit -> wait and retry
                    print(f"    Rate limit hit — waiting 65s (retry {attempt}/{max_retries})")
                    time.sleep(65)
                    continue
                print(f"    API error [{code}] for {start} -> {end}: {msg}")
                return []
            return data.get("values", [])
        except requests.exceptions.RequestException as exc:
            # Do not print the request URL: it contains the API key.
            print(f"    Network error (attempt {attempt}/{max_retries}): {type(exc).__name__}")
            time.sleep(10 * attempt)
    print(f"    Failed after {max_retries} retries for window {start} -> {end}")
    return []


def collect(api_key: str, windows) -> list:
    """Download every window, using the JSON cache in PARTS_DIR to resume."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    all_records, fetched, cached = [], 0, 0
    for i, (win_start, win_end) in enumerate(tqdm(windows, desc="Fetching batches")):
        part_file = PARTS_DIR / f"part_{win_start}_{win_end}.json"
        if part_file.exists():
            rows = json.loads(part_file.read_text())
            cached += 1
        else:
            rows = fetch_window(api_key, win_start, win_end)
            part_file.write_text(json.dumps(rows))
            fetched += 1
            if i < len(windows) - 1:
                time.sleep(SLEEP_BETWEEN)
        all_records.extend(rows)
    print(f"\nFetched via API: {fetched} | loaded from cache: {cached} | "
          f"raw rows: {len(all_records):,}")
    return all_records


def clean(records: list) -> pd.DataFrame:
    """Type-convert, de-duplicate, sort and validate the merged minute data."""
    df = pd.DataFrame(records)
    if df.empty:
        raise SystemExit("No data collected — check TWELVE_DATA_API_KEY and re-run.")
    df["datetime"] = pd.to_datetime(df["datetime"])
    for col in PRICE_COLS:
        df[col] = pd.to_numeric(df[col])

    before = len(df)
    df = df.drop_duplicates(subset="datetime", keep="last")
    print(f"Removed {before - len(df):,} duplicate rows")
    df = df.sort_values("datetime").reset_index(drop=True)
    df["symbol"] = SYMBOL
    df["exchange"] = EXCHANGE

    assert df["datetime"].is_monotonic_increasing, "Timestamps not sorted"
    assert df["datetime"].duplicated().sum() == 0, "Duplicates still present"
    assert df[PRICE_COLS].isnull().sum().sum() == 0, "Null values found"
    return df


def main() -> None:
    api_key = get_api_key("TWELVE_DATA_API_KEY")
    windows = build_date_windows(CHATGPT_DATE, END_DATE)
    print(f"Batches to fetch: {len(windows)} "
          f"(~{math.ceil(len(windows) / CALLS_PER_MINUTE)} min on the free tier)")
    print(f"Coverage: {windows[0][0]} -> {windows[-1][1]}")

    df = clean(collect(api_key, windows))
    print(f"\nFinal rows : {len(df):,}")
    print(f"Date range : {df['datetime'].min()} -> {df['datetime'].max()}")
    print(df.head(3).to_string(index=False))

    MINUTE_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(MINUTE_CSV, index=False)
    check = pd.read_csv(MINUTE_CSV, parse_dates=["datetime"])
    assert len(check) == len(df), "CSV row count mismatch"
    print(f"\nCSV saved: {MINUTE_CSV} ({MINUTE_CSV.stat().st_size / 1024**2:.2f} MB)")


if __name__ == "__main__":
    main()
