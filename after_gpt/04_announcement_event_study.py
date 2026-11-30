"""
After ChatGPT — Step 4: NVDA price behaviour on AI-announcement days.

For every company in announcements.py (17 AI labs / products, 395 announcements):
    A. list the tracked announcement dates
    B. slice the NVDA minute data for each announcement day
       (days before the dataset or when the market was closed are reported)
    C. build a per-day summary: open, high, low, close, volume, minute bars,
       open->close % change and UP/DOWN direction (+ product era)
    D. export:
         data/announcements/<company>/NVDA_<key>_summary.csv
         data/announcements/<company>/NVDA_<key>_full_minutes.csv
         data/announcements/<company>/NVDA_<key>_summary.xml
Finally all summaries are merged into data/announcements/all_companies_summary.csv,
which the visualisation script uses.

Run:
    python after_gpt/04_announcement_event_study.py            # all companies
    python after_gpt/04_announcement_event_study.py deepseek   # one or more keys
"""

import sys
from datetime import datetime
from xml.sax.saxutils import escape, quoteattr

import pandas as pd

from announcements import ALL_COMPANIES, AICompany
from config import ANNOUNCEMENTS_DIR, CHATGPT_DATE, EXCHANGE, MINUTE_CSV, SYMBOL

MASTER_CSV = ANNOUNCEMENTS_DIR / "all_companies_summary.csv"
LINE = "─" * 75


def load_minute_data():
    if not MINUTE_CSV.exists():
        raise SystemExit(f"{MINUTE_CSV} not found. Run 02_collect_minute_data.py first.")
    df = pd.read_csv(MINUTE_CSV, parse_dates=["datetime"])
    df["date_only"] = df["datetime"].dt.date.astype(str)
    return df, {d: g for d, g in df.groupby("date_only", sort=False)}


# ── B. Slice minute data for each announcement day ───────────────────────────
def extract_event_days(company: AICompany, by_day: dict) -> dict:
    events, missing = {}, []
    print(f"\nExtracting NVDA minute data for {company.display_name} announcements ...")
    for ann_date, label in company.announcements:
        if ann_date in events:          # two announcements on the same day
            events[ann_date]["label"] += f" + {label}"
            print(f"  + {ann_date} | combined with: {label}")
            continue
        day = by_day.get(ann_date)
        if day is None or day.empty:
            reason = ("BEFORE DATASET START (pre-ChatGPT release)" if ann_date < CHATGPT_DATE
                      else "NO MARKET DATA (weekend/holiday)")
            missing.append((ann_date, label, reason))
            print(f"  ! {ann_date} | {reason} | {label}")
            continue

        day = day.copy()
        day_open, day_close = day["open"].iloc[0], day["close"].iloc[-1]
        pct = round((day_close - day_open) / day_open * 100, 4)
        events[ann_date] = {
            "label": label,
            "era": company.era_for(ann_date),
            "note": company.market_notes.get(ann_date, ""),
            "data": day,
            "rows": len(day),
            "open": day_open,
            "close": day_close,
            "high": day["high"].max(),
            "low": day["low"].min(),
            "volume": day["volume"].sum(),
            "pct_change": pct,
        }
        era = f"[{events[ann_date]['era']}] " if company.era_in_summary else ""
        print(f"  ✓ {ann_date} | {era}{len(day):>3} rows | open {day_open:>8.3f} | "
              f"close {day_close:>8.3f} | {pct:>+6.2f}% | {label}")

    print(f"Days with market data: {len(events)} | missing: {len(missing)}")
    return events


# ── C. Summary table ─────────────────────────────────────────────────────────
def build_summary(company: AICompany, events: dict) -> pd.DataFrame:
    rows = []
    for ann_date, info in events.items():
        row = {"Date": ann_date}
        if company.era_in_summary:
            row["Era"] = info["era"]
        row.update({
            "Announcement": info["label"],
            "Open": round(info["open"], 3),
            "High": round(info["high"], 3),
            "Low": round(info["low"], 3),
            "Close": round(info["close"], 3),
            "Volume": int(info["volume"]),
            "Minute_Bars": info["rows"],
            "Pct_Change_%": info["pct_change"],
            "Direction": "UP" if info["pct_change"] >= 0 else "DOWN",
        })
        if company.market_notes:
            row["Market_Note"] = info["note"].strip()
        rows.append(row)
    return pd.DataFrame(rows).sort_values("Date").reset_index(drop=True)


def print_summary(company: AICompany, summary: pd.DataFrame) -> None:
    print(f"\nNVDA price summary on {company.display_name} announcement days\n{LINE}")
    print(summary.to_string(index=False))
    print(LINE)
    print(f"Days with data: {len(summary)} | "
          f"UP: {(summary['Direction'] == 'UP').sum()} | "
          f"DOWN: {(summary['Direction'] == 'DOWN').sum()}")
    if company.era_in_summary:
        print("By era:")
        for era, grp in summary.groupby("Era", sort=False):
            print(f"   [{era}] {len(grp)} days | avg % change {grp['Pct_Change_%'].mean():+.2f}%")
    best = summary.loc[summary["Pct_Change_%"].idxmax()]
    worst = summary.loc[summary["Pct_Change_%"].idxmin()]
    print(f"Biggest UP day  : {best['Announcement']} ({best['Pct_Change_%']:+.2f}%)")
    print(f"Biggest DOWN day: {worst['Announcement']} ({worst['Pct_Change_%']:+.2f}%)")


# ── D. Export ────────────────────────────────────────────────────────────────
def export(company: AICompany, events: dict, summary: pd.DataFrame) -> None:
    out_dir = ANNOUNCEMENTS_DIR / company.folder
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_csv = out_dir / f"NVDA_{company.key}_summary.csv"
    full_csv = out_dir / f"NVDA_{company.key}_full_minutes.csv"
    summary_xml = out_dir / f"NVDA_{company.key}_summary.xml"

    # 1. one row per announcement day
    summary.to_csv(summary_csv, index=False)

    # 2. every minute bar of every announcement day
    chunks = []
    for info in events.values():
        chunk = info["data"].copy()
        chunk["announcement"] = info["label"]
        if company.company is not None:
            chunk["company"] = company.company
        if company.final_era is not None:
            chunk[company.era_column] = info["era"]
        chunks.append(chunk)
    full = (pd.concat(chunks).sort_values("datetime").reset_index(drop=True)
              .drop(columns=["date_only"], errors="ignore"))
    full.to_csv(full_csv, index=False)

    # 3. XML version of the summary (text is escaped so labels like "A & B" stay valid)
    company_attr = f" company={quoteattr(company.xml_company)}" if company.xml_company else ""
    with open(summary_xml, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write(f'<{company.xml_root} symbol="{SYMBOL}" exchange="{EXCHANGE}"{company_attr} '
                f'generated="{datetime.now().isoformat()}" total_events="{len(summary)}">\n')
        for _, row in summary.iterrows():
            era = events[row["Date"]]["era"]
            era_attr = f" era={quoteattr(era)}" if era else ""
            f.write(f"  <AnnouncementDay{era_attr}>\n")
            for tag, col in [("Date", "Date"), ("Announcement", "Announcement"),
                             ("Open", "Open"), ("High", "High"), ("Low", "Low"),
                             ("Close", "Close"), ("Volume", "Volume"),
                             ("MinuteBars", "Minute_Bars"), ("PctChange", "Pct_Change_%"),
                             ("Direction", "Direction")]:
                f.write(f"    <{tag}>{escape(str(row[col]))}</{tag}>\n")
            if row.get("Market_Note"):
                f.write(f"    <MarketNote>{escape(row['Market_Note'])}</MarketNote>\n")
            f.write("  </AnnouncementDay>\n")
        f.write(f"</{company.xml_root}>\n")

    print(f"Saved {len(full):,} minute rows across {len(events)} days -> {out_dir}")


def run_company(company: AICompany, by_day: dict) -> pd.DataFrame:
    print(f"\n{'=' * 75}\n{company.display_name}: "
          f"{len(company.announcements)} announcements tracked "
          f"({company.announcements[0][0]} -> {company.announcements[-1][0]})\n{'=' * 75}")
    events = extract_event_days(company, by_day)
    summary = build_summary(company, events)
    print_summary(company, summary)
    export(company, events, summary)
    return summary


def main(keys) -> None:
    _, by_day = load_minute_data()
    selected = [c for c in ALL_COMPANIES if not keys or c.key in keys]
    if not selected:
        raise SystemExit(f"Unknown key(s) {keys}. Valid: {[c.key for c in ALL_COMPANIES]}")

    frames = []
    for company in selected:
        summary = run_company(company, by_day)
        frames.append(summary.assign(Company=company.display_name,
                                     Geography=company.geography))

    if not keys:  # only rebuild the master file on a full run
        master = pd.concat(frames, ignore_index=True).sort_values(["Date", "Company"])
        cols = ["Date", "Company", "Geography", "Era", "Announcement", "Open", "High",
                "Low", "Close", "Volume", "Minute_Bars", "Pct_Change_%", "Direction"]
        master[cols].to_csv(MASTER_CSV, index=False)
        print(f"\nMaster summary: {len(master):,} events, "
              f"{master['Company'].nunique()} companies -> {MASTER_CSV}")


if __name__ == "__main__":
    main(sys.argv[1:])
