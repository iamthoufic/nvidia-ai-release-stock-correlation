"""
Alternative source 3 — Massive (formerly Polygon.io) 1-minute aggregates.

Key: environment variable POLYGON_API_KEY  (works on api.massive.com or api.polygon.io)

Result during the project: the free plan only covers ~2 years of history, so
requests before mid-2024 returned 403. This script therefore starts inside the
free-tier window, retries with back-off on 429 (rate limit) and skips chunks
outside the plan's history.

The window is split into ~3-month chunks (under the 50k-bars-per-request cap);
each chunk is saved separately and skipped on re-runs.

Output: after_gpt/data/alternative_sources/polygon_chunks/NVDA_<start>_<end>.csv

Run:
    python after_gpt/alternative_sources/polygon_minutes.py
"""

import sys
import time
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import DATA_DIR, SYMBOL, get_api_key  # noqa: E402

BASE = "https://api.massive.com"     # or "https://api.polygon.io"
END = "2026-05-31"
PAUSE = 15
OUT_DIR = DATA_DIR / "alternative_sources" / "polygon_chunks"


def get_with_retry(url: str, params: dict, max_retries: int = 5) -> dict:
    """GET with exponential back-off on HTTP 429."""
    for attempt in range(max_retries):
        r = requests.get(url, params=params, timeout=60)
        if r.status_code == 429:
            wait = 15 * (attempt + 1)
            print(f"    429 rate-limited; waiting {wait}s")
            time.sleep(wait)
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("Still rate-limited after retries")


def fetch_range(api_key: str, start: str, end: str) -> list:
    """All 1-minute bars in [start, end], following `next_url` pagination.
    The key is sent as a query parameter but never printed or logged."""
    url = f"{BASE}/v2/aggs/ticker/{SYMBOL}/range/1/minute/{start}/{end}"
    params = {"adjusted": "true", "sort": "asc", "limit": 50000, "apiKey": api_key}
    rows = []
    while url:
        data = get_with_retry(url, params)
        rows.extend(data.get("results", []))
        url = data.get("next_url")
        params = {"apiKey": api_key}    # next_url already carries the other params
        if url:
            time.sleep(PAUSE)
    return rows


def main() -> None:
    api_key = get_api_key("POLYGON_API_KEY")
    # Free tier reaches ~2 years back; start safely inside that window
    start = (pd.Timestamp.today() - pd.DateOffset(years=2) + pd.Timedelta(days=7)).strftime("%Y-%m-%d")
    print(f"Free-tier window: {start} -> {END}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    edges = pd.date_range(start, END, freq="3MS").tolist()
    if not edges or edges[-1] != pd.Timestamp(END):
        edges.append(pd.Timestamp(END))
    ranges = [(edges[i].strftime("%Y-%m-%d"), (edges[i + 1] - pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
              for i in range(len(edges) - 1)]

    for s, e in ranges:
        path = OUT_DIR / f"NVDA_{s}_{e}.csv"
        if path.exists():
            print(f"  skip {s} -> {e}")
            continue
        try:
            rows = fetch_range(api_key, s, e)
            if rows:
                pd.DataFrame(rows).to_csv(path, index=False)
                print(f"  saved {s} -> {e} ({len(rows)} bars)")
            else:
                print(f"  no data {s} -> {e}")
            time.sleep(PAUSE)
        except requests.HTTPError as exc:
            # Print only the status code: the request URL contains the API key.
            status = exc.response.status_code if exc.response is not None else "?"
            if status == 403:
                print(f"  403 {s} -> {e}: outside your plan's history — skipping")
            else:
                print(f"  FAILED {s} -> {e}: HTTP {status}")


if __name__ == "__main__":
    main()
