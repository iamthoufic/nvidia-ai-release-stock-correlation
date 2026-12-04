# The ChatGPT Effect on NVIDIA

### A Big Data Analytics study of NVDA stock performance before and after the generative-AI boom

Did NVIDIA's stock behave differently after ChatGPT's public release on **30 Nov 2022**, and does it react on the days AI companies announce new models and products?

The project has two parts:

| Period | Window | Granularity | What it covers |
|---|---|---|---|
| **Before GPT** | 22 Jan 1999 (IPO) → 30 Nov 2022 | Daily (6,005 trading days) | Returns, volatility, distribution shape, extreme moves, stationarity |
| **After GPT** | 30 Nov 2022 → 29 May 2026 | Daily (876 days) + **1-minute** (340,346 bars) | Event study of NVDA on **395 announcements from 17 AI companies**, plus 10 charts |

### Presentation deck — *AI Ripple Effect*

An interactive four-page deck lives in [`docs/`](docs/) and is served with GitHub Pages:

| Page | File |
|---|---|
| 01 · Origin Story | [`docs/pages/01-origin-story.html`](docs/pages/01-origin-story.html) |
| 02 · Command Center | [`docs/pages/02-command-center.html`](docs/pages/02-command-center.html) |
| 03 · East vs West Deep Dive | [`docs/pages/03-east-vs-west-deep-dive.html`](docs/pages/03-east-vs-west-deep-dive.html) |
| 04 · Announcement DNA | [`docs/pages/04-announcement-dna.html`](docs/pages/04-announcement-dna.html) |

Controls: `←` / `→` to change page, `Space` to toggle auto-loop. To view it locally, run `python -m http.server --directory docs` and open http://localhost:8000.

---

## Team

**Course:** Big Data Analytics (PMDS507L), M.Sc. Data Science

| Team member |
|---|
| Mohamed Thoufic |
| Nistal Gigi Thomas |
| Rimisha K |

---

## Repository layout

```
nvidia-ai-release-stock-correlation/
├── before_gpt/                          # NVDA from IPO to ChatGPT release
│   ├── 01_collect_daily_data.py         # yfinance daily OHLCV + features
│   ├── 02_exploratory_analysis.py       # quality checks, stats, normality, outliers, ADF
│   └── data/
│       └── NVDA_IPO_to_ChatGPT.csv      # 6,005 daily rows, 1999-01-22 → 2022-11-30
│
├── after_gpt/                           # NVDA from ChatGPT release to May 2026
│   ├── config.py                        # paths, study window, API-key loading (env vars)
│   ├── announcements.py                 # 17 AI companies, 395 dated announcements, eras
│   ├── 01_collect_daily_data.py         # yfinance daily OHLCV + same features as before_gpt
│   ├── 02_collect_minute_data.py        # Twelve Data 1-minute bars (resumable batches)
│   ├── 03_export_xml_and_validate.py    # CSV → XML export + cross-validation
│   ├── 04_announcement_event_study.py   # NVDA behaviour on every announcement day
│   ├── 05_visualizations.py             # charts V1–V10
│   ├── alternative_sources/             # other minute-data APIs that were tried
│   │   ├── yfinance_recent_minutes.py   #   Yahoo: last ~7 days only
│   │   ├── alpha_vantage_minutes.py     #   Alpha Vantage: month= is premium-only
│   │   └── polygon_minutes.py           #   Massive/Polygon: free tier ≈ 2 years
│   ├── data/
│   │   ├── NVDA_ChatGPT_to_May2026.csv  # 876 daily rows, 2022-11-30 → 2026-05-29
│   │   ├── minute/NVDA_minute_data.csv  # 340,346 one-minute bars
│   │   └── announcements/
│   │       ├── all_companies_summary.csv        # 339 announcement trading days, all companies
│   │       └── <company>_announcements/
│   │           ├── NVDA_<company>_summary.csv       # one row per announcement day
│   │           ├── NVDA_<company>_full_minutes.csv  # every minute bar of those days
│   │           └── NVDA_<company>_summary.xml
│   └── figures/                         # viz_V1 … viz_V10 PNGs
│
├── docs/                            # GitHub Pages site: "AI Ripple Effect" deck
│   ├── index.html                   # deck shell (navigation, auto-loop)
│   └── pages/01…04-*.html           # the four deck pages
│
├── requirements.txt
├── .env.example                         # names of the API-key environment variables
└── .gitignore
```

---

## Data included

All data for the studied periods is in the repo, so every analysis script runs without an API key.

| File | Rows | Period | Columns |
|---|---|---|---|
| `before_gpt/data/NVDA_IPO_to_ChatGPT.csv` | 6,005 | 1999-01-22 → 2022-11-30 | Date, Adj Close, Close, High, Low, Open, Volume, Daily_Return, Log_Return, MA_20, MA_50, MA_200, Volatility_20d, Period |
| `after_gpt/data/NVDA_ChatGPT_to_May2026.csv` | 876 | 2022-11-30 → 2026-05-29 | same as above |
| `after_gpt/data/minute/NVDA_minute_data.csv` | 340,346 | 2022-11-30 09:30 → 2026-05-29 15:59 (New York time) | datetime, open, high, low, close, volume, symbol, exchange |
| `after_gpt/data/announcements/*/…_summary.csv` | 9–29 per company | announcement days | Date, Era, Announcement, Open, High, Low, Close, Volume, Minute_Bars, Pct_Change_%, Direction |
| `after_gpt/data/announcements/*/…_full_minutes.csv` | 3.5k–11k per company | announcement days | minute bars + announcement, company, era |

Not committed, because they can be regenerated: the 66 MB minute-level XML (`03_export_xml_and_validate.py` rebuilds it) and the raw API batch cache (`data/minute/parts/`).

Sources: daily prices from Yahoo Finance (`yfinance`), minute bars from [Twelve Data](https://twelvedata.com). Prices are split-adjusted (NVDA did a 4:1 split in 2021 and a 10:1 split in 2024).

---

## Setup

```bash
git clone https://github.com/iamthoufic/nvidia-ai-release-stock-correlation.git
cd nvidia-ai-release-stock-correlation
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### API keys (only needed to re-download minute data)

Keys are **never** stored in the code. They are read from environment variables, or from a local `.env` file that git ignores:

```bash
cp .env.example .env      # then paste your own keys into .env
```

| Variable | Used by | Get one |
|---|---|---|
| `TWELVE_DATA_API_KEY` | `after_gpt/02_collect_minute_data.py` | https://twelvedata.com (free tier) |
| `ALPHA_VANTAGE_API_KEY` | `alternative_sources/alpha_vantage_minutes.py` | https://www.alphavantage.co |
| `POLYGON_API_KEY` | `alternative_sources/polygon_minutes.py` | https://massive.com / https://polygon.io |

Yahoo Finance (`yfinance`) needs no key.

---

## How to run

Run from the repository root. The data is already included, so you can skip the collection steps and start with the analysis.

**Before GPT**

```bash
python before_gpt/01_collect_daily_data.py      # optional: re-download daily data
python before_gpt/02_exploratory_analysis.py
```

**After GPT**

```bash
python after_gpt/01_collect_daily_data.py       # optional: re-download daily data
python after_gpt/02_collect_minute_data.py      # optional: needs TWELVE_DATA_API_KEY (~3 min of API calls)
python after_gpt/03_export_xml_and_validate.py  # optional: builds the large XML
python after_gpt/04_announcement_event_study.py # event study for all 17 companies
python after_gpt/04_announcement_event_study.py deepseek anthropic   # or just some
python after_gpt/05_visualizations.py           # writes figures/viz_V1 … V10
```

Company keys for step 4: `openai`, `bard_gemini`, `anthropic`, `grok`, `mistral`, `copilot`, `perplexity`, `deepseek`, `qwen`, `kimi`, `meta`, `bytedance`, `mscopilot`, `nvidia_ai`, `sarvam`, `baidu`, `tencent`.

To track another company, add an `AICompany(...)` entry to `after_gpt/announcements.py` and include it in `ALL_COMPANIES`.

---

## Method

### Before GPT (1999 → 2022)
1. **Features:** daily and log returns, 20/50/200-day moving averages, 20-day rolling volatility.
2. **Data quality:** missing values, duplicate dates, calendar gaps (the largest gap is the 9/11 market closure).
3. **Descriptive statistics:** annualised mean return **43.95 %**, annualised volatility **60.70 %**.
4. **Distribution:** skewness 0.585, excess kurtosis 11.45. Jarque-Bera rejects normality, so returns have fat tails.
5. **Extreme moves:** 76 days beyond ±3σ, e.g. +42 % on 2000-03-07 and −35 % on 2004-08-06.
6. **Stationarity (ADF):** prices are non-stationary (p = 0.90) and returns are stationary (p < 0.001). Correlation work therefore uses returns, not prices.

### After GPT (2022 → 2026)
For every announcement in `announcements.py` the event study:
1. takes all NVDA 1-minute bars of that trading day (weekend and holiday announcements are reported and skipped),
2. computes open, high, low, close, volume, number of bars and the **open → close % change**,
3. tags the day UP or DOWN and assigns the company's product **era** (e.g. *Claude 3*, *Grok 4*, *V3 / R1 Disruption*),
4. exports per-company summaries and minute data, and a master file for all companies.

## Key results (after GPT)

| Company | Announcement days | Avg NVDA % change | Share of UP days |
|---|---:|---:|---:|
| Microsoft Copilot | 25 | +0.71 % | 64 % |
| xAI / Grok | 17 | +0.56 % | 71 % |
| Perplexity AI | 29 | +0.54 % | 62 % |
| Alibaba / Qwen | 28 | +0.43 % | 57 % |
| Baidu / ERNIE | 16 | +0.41 % | 44 % |
| Google / Gemini | 25 | +0.10 % | 56 % |
| OpenAI / ChatGPT | 20 | +0.09 % | 50 % |
| Anthropic / Claude | 24 | −0.09 % | 46 % |
| DeepSeek | 16 | −0.09 % | 38 % |
| NVIDIA's own AI launches | 18 | −1.15 % | 44 % |

* Across all 339 announcement trading days, NVDA moved **+0.16 %** on average from open to close (179 UP, 160 DOWN).
* The most dramatic event is **27 Jan 2025**, when the DeepSeek-R1 app reached #1 on the US App Store. NVDA closed **−18.6 %** below the previous close (daily data). Most of the drop was an overnight gap, so the open→close move used by this event study is "only" −5.0 %. Open→close changes therefore understate news that breaks outside market hours.
* NVIDIA's own launches (GTC keynotes, etc.) were on average *down* days, consistent with "buy the rumour, sell the news".
* Daily data after ChatGPT gives an annualised mean return of about 85 % at about 49 % volatility, compared with 44 % / 61 % for 1999–2022.

<p align="center">
  <img src="after_gpt/figures/viz_V1_timeline_all_announcements.png" width="100%"><br>
  <img src="after_gpt/figures/viz_V2_avg_pct_per_company.png" width="49%">
  <img src="after_gpt/figures/viz_V5_heatmap_company_year.png" width="49%"><br>
  <img src="after_gpt/figures/viz_V10_extreme_events.png" width="49%">
  <img src="after_gpt/figures/viz_V9_cumulative_return_vs_events.png" width="49%">
</p>

> **Limitations:** this is a descriptive event study. Open-to-close moves on an announcement day also reflect macro news, earnings and market-wide moves. They miss overnight gaps, and announcement dates were compiled by the team. The results show associations, not causation.

---

*Academic project — not investment advice.*
