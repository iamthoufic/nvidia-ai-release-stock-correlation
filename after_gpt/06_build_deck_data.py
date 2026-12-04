"""
After ChatGPT — Step 6: build the data file used by the presentation deck (docs/).

Every deck page reads the SAME numbers from these generated files, so the pages
cannot contradict each other or the analysis in this repo:

    docs/data/deck-data.js   events, daily prices, headline stats, rolling averages,
                             regime-change significance tests
    docs/data/intraday.js    real 5-minute NVDA price path for every announcement day

Inputs:
    after_gpt/data/announcements/all_companies_summary.csv   (step 4)
    after_gpt/data/announcements/*/NVDA_*_full_minutes.csv   (step 4)
    before_gpt/data/NVDA_IPO_to_ChatGPT.csv, after_gpt/data/NVDA_ChatGPT_to_May2026.csv

Run:
    python after_gpt/06_build_deck_data.py
"""

import json
import re

import pandas as pd
from scipy import stats

from announcements import ALL_COMPANIES
from config import ANNOUNCEMENTS_DIR, CHATGPT_DATE, DAILY_CSV, REPO_ROOT

OUT_DIR = REPO_ROOT / "docs" / "data"
BEFORE_DAILY = REPO_ROOT / "before_gpt" / "data" / "NVDA_IPO_to_ChatGPT.csv"
DEEPSEEK_DATE = "2025-01-27"
ROLLING_DAYS = 90

# Short names used on the deck, and East (China / India) vs West (US / Europe)
SHORT = {
    "OpenAI / ChatGPT": "OpenAI", "Google / Gemini": "Gemini", "Anthropic / Claude": "Anthropic",
    "xAI / Grok": "Grok", "Mistral AI": "Mistral", "GitHub Copilot": "GitHub Copilot",
    "Perplexity AI": "Perplexity", "DeepSeek": "DeepSeek", "Alibaba / Qwen": "Qwen",
    "Moonshot / Kimi": "Kimi", "Meta / Llama": "Meta", "ByteDance / Doubao": "ByteDance",
    "Microsoft Copilot": "MS Copilot", "NVIDIA AI": "NVIDIA AI", "Sarvam AI": "Sarvam",
    "Baidu / ERNIE": "Baidu", "Tencent / Hunyuan": "Tencent",
}
REGION = {"USA": "west", "Europe": "west", "China": "east", "India": "east"}

# ── Announcement type (one primary type per announcement) ───────────────────
# Checked in this order; the first matching rule wins, anything else is a model release.
TYPE_RULES = [
    ("open", r"open[- ]?sourc|open[- ]weight|open commercial licen|apache|mit licen|weights released|open model"),
    ("funding", r"\braises?\b|funding|valuation|series [a-e]\b|\$\d+(\.\d+)?\s?[mb]n? (round|raise)|investment from"),
    ("milestone", r"\b\d+\s?[mb]\+? (users|mau|dau|downloads|weekly)|#1|tops? (the )?app store|"
                  r"\bmau\b|\bdau\b|(million|billion) (users|downloads|monthly)|monthly active users|"
                  r"milestone|surpass"),
    ("partnership", r"partner|integrat|alliance|\bdeal\b|acquir|joins|collaboration with|with apple|telegram"),
    # a new model / model family, even when the headline also mentions a product or plan
    ("model", r"\bmodels?\b|reasoning|\bllm\b|\bmoe\b|\b\d+(\.\d+)?b\b|\bo\d(-mini|-pro)?\b"),
    ("product", r"\bapp\b|apps? launch|plan\b|tier|pricing|price cut|\bpro\b \(|\$\d+/(user/)?month|search|"
                r"365 copilot|connect 20|glasses|spaces|"
                r"canvas|voice|store|browser|assistant|chatbot|for (business|education|enterprise)|"
                r"enterprise|workspace|\bpc\b|extension|agent mode|platform|launched? (in|on|to)|"
                r"rolled out|available (to|for|in)|\bga\b|generally available|keynote|summit|"
                r"conference|i/o|devday|build 20|gtc|universe"),
]


def classify(text: str) -> str:
    low = text.lower()
    for type_, pattern in TYPE_RULES:
        if re.search(pattern, low):
            return type_
    return "model"


def load_events() -> pd.DataFrame:
    df = pd.read_csv(ANNOUNCEMENTS_DIR / "all_companies_summary.csv")
    df["company"] = df["Company"].map(SHORT)
    df["region"] = df["Geography"].map(REGION)
    df["type"] = df["Announcement"].map(classify)
    assert df["company"].notna().all() and df["region"].notna().all()
    return df.sort_values(["Date", "company"]).reset_index(drop=True)


def daily_prices() -> pd.DataFrame:
    before = pd.read_csv(BEFORE_DAILY, usecols=["Date", "Close"])
    after = pd.read_csv(DAILY_CSV, usecols=["Date", "Close"])
    prices = pd.concat([before[before["Date"] < CHATGPT_DATE], after]).drop_duplicates("Date")
    return prices.sort_values("Date").reset_index(drop=True)


def headline_stats(ev: pd.DataFrame, prices: pd.DataFrame) -> dict:
    after = prices[prices["Date"] >= CHATGPT_DATE]
    y2022 = prices[(prices["Date"] >= "2022-01-01") & (prices["Date"] < CHATGPT_DATE)]
    prev_peak = prices[prices["Date"] < "2022-01-01"]
    baseline = prices[prices["Date"] < CHATGPT_DATE].iloc[-1]
    ath = after.loc[after["Close"].idxmax()]
    lo = ev.loc[ev["Pct_Change_%"].idxmin()]
    hi = ev.loc[ev["Pct_Change_%"].idxmax()]

    ds_day = prices.index[prices["Date"] == DEEPSEEK_DATE][0]
    ds_close_to_close = (prices.at[ds_day, "Close"] / prices.at[ds_day - 1, "Close"] - 1) * 100
    ds_event = ev[(ev["Date"] == DEEPSEEK_DATE) & (ev["company"] == "DeepSeek")].iloc[0]

    def event_brief(row):
        return {"date": row["Date"], "company": row["company"], "ann": row["Announcement"],
                "pct": round(row["Pct_Change_%"], 2)}

    by_co = ev.groupby("company")["Pct_Change_%"].mean().sort_values()
    return {
        "events": int(len(ev)),
        "event_days": int(ev["Date"].nunique()),
        "companies": int(ev["company"].nunique()),
        "first_date": ev["Date"].min(),
        "last_date": ev["Date"].max(),
        "baseline": {"date": baseline["Date"], "close": round(baseline["Close"], 2)},
        "ath": {"date": ath["Date"], "close": round(ath["Close"], 2)},
        "gain_pct": round((ath["Close"] / baseline["Close"] - 1) * 100, 0),
        "range_2022": {"low": round(y2022["Close"].min(), 2), "high": round(y2022["Close"].max(), 2)},
        "prior_peak": {"date": prev_peak.loc[prev_peak["Close"].idxmax(), "Date"],
                       "close": round(prev_peak["Close"].max(), 2)},
        "drawdown_2022_pct": round((y2022["Close"].min() / prev_peak["Close"].max() - 1) * 100, 0),
        "biggest_drop": event_brief(lo),
        "biggest_spike": event_brief(hi),
        "most_bullish": {"company": by_co.index[-1], "avg": round(by_co.iloc[-1], 2)},
        "most_bearish": {"company": by_co.index[0], "avg": round(by_co.iloc[0], 2)},
        "avg_move": round(ev["Pct_Change_%"].mean(), 2),
        "up_days": int((ev["Direction"] == "UP").sum()),
        "deepseek": {
            "open_to_close_pct": round(ds_event["Pct_Change_%"], 2),
            "close_to_close_pct": round(ds_close_to_close, 2),
            "close": round(prices.at[ds_day, "Close"], 2),
            "prev_close": round(prices.at[ds_day - 1, "Close"], 2),
        },
    }


def regime_tests(ev: pd.DataFrame) -> dict:
    """Did announcement-day moves change after the DeepSeek shock?
    Welch t-test (means), Mann-Whitney U (distributions), Levene (variance)."""
    out = {"cutoff": DEEPSEEK_DATE}
    for region in ("east", "west"):
        sub = ev[ev["region"] == region]
        pre = sub[sub["Date"] < DEEPSEEK_DATE]["Pct_Change_%"]
        post = sub[sub["Date"] >= DEEPSEEK_DATE]["Pct_Change_%"]
        out[region] = {
            "n_pre": int(len(pre)), "n_post": int(len(post)),
            "mean_pre": round(pre.mean(), 2), "mean_post": round(post.mean(), 2),
            "std_pre": round(pre.std(), 2), "std_post": round(post.std(), 2),
            "welch_p": round(stats.ttest_ind(pre, post, equal_var=False).pvalue, 3),
            "mannwhitney_p": round(stats.mannwhitneyu(pre, post).pvalue, 3),
            "levene_p": round(stats.levene(pre, post).pvalue, 3),
        }
    return out


def rolling_by_month(ev: pd.DataFrame) -> dict:
    """For each month-end: mean move of the region's events in the trailing 90 days."""
    ev = ev.assign(d=pd.to_datetime(ev["Date"]))
    months = pd.date_range(ev["d"].min().replace(day=1), ev["d"].max(), freq="ME")
    out = {}
    for region in ("east", "west"):
        sub = ev[ev["region"] == region]
        pts = []
        for m_end in months:
            win = sub[(sub["d"] > m_end - pd.Timedelta(days=ROLLING_DAYS)) & (sub["d"] <= m_end)]
            if len(win):
                pts.append({"x": m_end.strftime("%Y-%m"), "y": round(win["Pct_Change_%"].mean(), 4),
                            "n": int(len(win))})
        out[region] = pts
    return out


def intraday_paths(dates) -> dict:
    """Real 5-minute closes (09:30-15:55) for each announcement day."""
    frames = [pd.read_csv(p, usecols=["datetime", "close"])
              for p in ANNOUNCEMENTS_DIR.glob("*/NVDA_*_full_minutes.csv")]
    minutes = pd.concat(frames).drop_duplicates("datetime")
    minutes["datetime"] = pd.to_datetime(minutes["datetime"])
    minutes = minutes.set_index("datetime").sort_index()
    paths = {}
    for date in sorted(set(dates)):
        day = minutes.loc[date:date + " 23:59", "close"]
        if day.empty:
            continue
        five = day.resample("5min").last().dropna()
        paths[date] = [round(v, 2) for v in five.tolist()]
    return paths


def write_js(path, var: str, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    path.write_text(
        "// GENERATED by after_gpt/06_build_deck_data.py from the CSVs in this repo.\n"
        "// Do not edit by hand: re-run the script instead.\n"
        f"window.{var} = {body};\n", encoding="utf-8")
    print(f"Wrote {path} ({path.stat().st_size / 1024:.0f} KB)")


def main() -> None:
    ev = load_events()
    prices = daily_prices()
    deck = {
        "stats": headline_stats(ev, prices),
        "regime": regime_tests(ev),
        "rolling": rolling_by_month(ev),
        "companies": [{"company": SHORT[c.display_name], "full": c.display_name,
                       "region": REGION[c.geography]} for c in ALL_COMPANIES],
        "events": [
            {"date": r["Date"], "company": r["company"], "full": r["Company"], "region": r["region"],
             "ann": r["Announcement"], "era": r["Era"] if isinstance(r["Era"], str) else "",
             "type": r["type"], "open": round(r["Open"], 2), "close": round(r["Close"], 2),
             "pct": round(r["Pct_Change_%"], 2)}
            for _, r in ev.iterrows()
        ],
        "prices": [[d, round(c, 2)] for d, c in
                   prices[prices["Date"] >= "2022-01-01"][["Date", "Close"]].itertuples(index=False)],
    }
    write_js(OUT_DIR / "deck-data.js", "DECK", deck)
    write_js(OUT_DIR / "intraday.js", "INTRADAY", intraday_paths(ev["Date"]))

    s, r = deck["stats"], deck["regime"]
    print(f"\n{s['events']} events, {s['companies']} companies | biggest drop {s['biggest_drop']} | "
          f"spike {s['biggest_spike']}")
    print("types:", ev["type"].value_counts().to_dict())
    for region in ("east", "west"):
        print(region, r[region])


if __name__ == "__main__":
    main()
