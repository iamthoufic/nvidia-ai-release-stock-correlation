"""
After ChatGPT — Step 3: export the minute data to XML and cross-validate CSV vs XML.

Input  : after_gpt/data/minute/NVDA_minute_data.csv
Output : after_gpt/data/minute/NVDA_minute_data.xml   (~66 MB, git-ignored)

The XML is written line-by-line (no in-memory DOM) so ~340k rows fit in memory
easily. Validation then re-reads the CSV and spot-checks the first, middle and
last <Bar> of the XML with iterparse.

Run:
    python after_gpt/03_export_xml_and_validate.py
"""

import xml.etree.ElementTree as ET
from datetime import datetime

import pandas as pd

from config import EXCHANGE, MINUTE_CSV, MINUTE_XML, SYMBOL, TIMEZONE

PRICE_COLS = ["open", "high", "low", "close", "volume"]


def export_xml(df: pd.DataFrame) -> None:
    print(f"Writing XML ({len(df):,} rows) ...")
    start = datetime.now()
    with open(MINUTE_XML, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write(f'<StockData symbol="{SYMBOL}" exchange="{EXCHANGE}" interval="1min" '
                f'timezone="{TIMEZONE}" rows="{len(df)}" '
                f'generated="{datetime.now().isoformat()}">\n')
        for i, row in enumerate(df.itertuples(index=False), start=1):
            f.write("  <Bar>\n"
                    f"    <Datetime>{row.datetime}</Datetime>\n"
                    f"    <Open>{row.open:.4f}</Open>\n"
                    f"    <High>{row.high:.4f}</High>\n"
                    f"    <Low>{row.low:.4f}</Low>\n"
                    f"    <Close>{row.close:.4f}</Close>\n"
                    f"    <Volume>{int(row.volume)}</Volume>\n"
                    "  </Bar>\n")
            if i % 50_000 == 0:
                print(f"   written {i:,} / {len(df):,} ({i / len(df):.0%})")
        f.write("</StockData>\n")
    secs = (datetime.now() - start).seconds
    print(f"XML saved: {MINUTE_XML} ({MINUTE_XML.stat().st_size / 1024**2:.2f} MB, {secs}s)")


def spot_check_xml(df: pd.DataFrame) -> list:
    """Compare the first/middle/last XML bars with the DataFrame. Returns errors."""
    targets = {0: "First row", len(df) // 2: "Middle row", len(df) - 1: "Last row"}
    found, idx, bar = {}, -1, {}
    for event, elem in ET.iterparse(MINUTE_XML, events=("start", "end")):
        if event == "start" and elem.tag == "Bar":
            idx += 1
            bar = {}
        elif event == "end":
            if elem.tag in ("Datetime", "Open", "High", "Low", "Close", "Volume"):
                bar[elem.tag] = elem.text
            elif elem.tag == "Bar":
                if idx in targets:
                    found[idx] = dict(bar)
                elem.clear()   # free memory immediately

    errors = []
    for i, label in targets.items():
        if i not in found:
            errors.append(f"{label} not found in XML")
            continue
        xml_dt, mem_dt = pd.to_datetime(found[i]["Datetime"]), df["datetime"].iloc[i]
        status = "OK " if xml_dt == mem_dt else "BAD"
        print(f"   [{status}] {label}: XML={xml_dt}  CSV={mem_dt}")
        if xml_dt != mem_dt:
            errors.append(f"{label} timestamp mismatch")
    return errors


def main() -> None:
    if not MINUTE_CSV.exists():
        raise SystemExit(f"{MINUTE_CSV} not found. Run 02_collect_minute_data.py first.")
    df = pd.read_csv(MINUTE_CSV, parse_dates=["datetime"])
    df = df.sort_values("datetime").reset_index(drop=True)

    export_xml(df)

    print("\nValidation")
    errors = []
    print(f"   CSV rows: {len(df):,} | {df['datetime'].min()} -> {df['datetime'].max()}")
    errors += spot_check_xml(df)
    if not df["datetime"].is_monotonic_increasing:
        errors.append("Timestamps not sorted")
    if df["datetime"].duplicated().any():
        errors.append(f"{df['datetime'].duplicated().sum()} duplicate timestamps")
    if df[PRICE_COLS].isnull().sum().sum():
        errors.append("Null values in price columns")

    if errors:
        print("\nSOME VALIDATIONS FAILED:")
        for err in errors:
            print(f"   - {err}")
        raise SystemExit(1)
    print("\nALL VALIDATIONS PASSED")


if __name__ == "__main__":
    main()
