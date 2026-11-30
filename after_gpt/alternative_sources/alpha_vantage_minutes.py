"""
Alternative source 2 — Alpha Vantage 1-minute bars, month by month.

Key: environment variable ALPHA_VANTAGE_API_KEY
     (free key: https://www.alphavantage.co/support/#api-key)

Result during the project: the `month=` parameter of TIME_SERIES_INTRADAY is a
premium feature, so the free tier returned an "Information" message instead of
data. Kept for reproducibility / for anyone with a premium key.
The script saves one CSV per month and skips months already on disk, so it can
be resumed across days (free tier: 25 requests/day).

Output: after_gpt/data/alternative_sources/alpha_vantage_months/NVDA_<YYYY-MM>.csv

Run:
    python after_gpt/alternative_sources/alpha_vantage_minutes.py
"""

import sys
import time
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import DATA_DIR, SYMBOL, get_api_key  # noqa: E402

URL = "https://www.alphavantage.co/query"
INTERVAL = "1min"
START_YM, END_YM = "2022-11", "2026-05"
ADJUSTED = "true"      # split/dividend adjusted (handles the 2024 10:1 split)
EXT_HOURS = "true"     # include pre/post market; "false" = regular hours only
PAUSE_SEC = 15         # ~4 requests/min, under the 5/min limit
OUT_DIR = DATA_DIR / "alternative_sources" / "alpha_vantage_months"


def fetch_month(api_key: str, month: str) -> pd.DataFrame:
    params = {
        "function": "TIME_SERIES_INTRADAY", "symbol": SYMBOL, "interval": INTERVAL,
        "month": month, "outputsize": "full", "adjusted": ADJUSTED,
        "extended_hours": EXT_HOURS, "datatype": "csv", "apikey": api_key,
    }
    r = requests.get(URL, params=params, timeout=60)
    r.raise_for_status()
    text = r.text.strip()
    # The API answers with JSON (not CSV) when rate-limited or on error
    if text.startswith("{"):
        raise RuntimeError(f"API message instead of data: {text[:200]}")
    return pd.read_csv(StringIO(text))


def main() -> None:
    api_key = get_api_key("ALPHA_VANTAGE_API_KEY")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    months = pd.period_range(START_YM, END_YM, freq="M").strftime("%Y-%m").tolist()

    done, failed = [], []
    for month in months:
        path = OUT_DIR / f"NVDA_{month}.csv"
        if path.exists():
            done.append(month)
            continue
        try:
            df = fetch_month(api_key, month)
            df.to_csv(path, index=False)
            done.append(month)
            print(f"  saved {month} ({len(df)} rows)")
            time.sleep(PAUSE_SEC)
        except Exception as exc:  # noqa: BLE001
            failed.append(month)
            print(f"  FAILED {month}: {exc}")
            msg = str(exc).lower()
            if "rate" in msg or "limit" in msg or "premium" in msg:
                print("Stopping: daily limit or premium-only endpoint. Re-run later to resume.")
                break

    print(f"\nMonths on disk: {len(done)} / {len(months)}")
    if failed:
        print("Not fetched:", failed)


if __name__ == "__main__":
    main()
