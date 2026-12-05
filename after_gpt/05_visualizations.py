"""
After ChatGPT — Step 5: charts comparing NVDA price moves with AI announcements.

Inputs : after_gpt/data/minute/NVDA_minute_data.csv
         after_gpt/data/announcements/all_companies_summary.csv  (from step 4)
Output : after_gpt/figures/viz_V1 ... viz_V10 (*.png)

    V1  NVDA price timeline with every announcement overlaid
    V2  Average NVDA % change on announcement days, per company
    V3  UP vs DOWN announcement days, per company (stacked)
    V4  Scatter of every announcement event (largest moves annotated)
    V5  Heatmap: average % change by company x year
    V6  Box plot of % change distribution per company
    V7  Rolling 90-day announcement count vs NVDA price
    V8  Average % change grouped by geography (USA / China / Europe / India)
    V9  Cumulative NVDA return vs cumulative announcement count
    V10 Top-10 biggest UP and DOWN announcement days

Run:
    python after_gpt/05_visualizations.py            # save PNGs
    python after_gpt/05_visualizations.py --show     # also open each chart
"""

import sys

import matplotlib

if "--show" not in sys.argv:
    matplotlib.use("Agg")   # headless: just write the PNG files

import matplotlib.dates as mdates
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw   # installed with matplotlib

from announcements import ALL_COMPANIES
from config import ANNOUNCEMENTS_DIR, FIGURES_DIR, MINUTE_CSV

BG = "#ffffff"
TITLE = "#1f2328"
MUTED = "#57606a"
EDGE = "#d0d7de"
PANEL = "#f6f8fa"
UP, DOWN = "#2ea043", "#e74c3c"
NVDA_GREEN = "#5a8f00"

COMPANY_COLORS = {c.display_name: c.color for c in ALL_COMPANIES}
GEO_COLORS = {"USA": "#3b82f6", "China": "#8b5cf6", "Europe": "#f59e0b", "India": "#10b981"}

plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": BG, "axes.edgecolor": EDGE,
    "axes.labelcolor": TITLE, "xtick.color": MUTED, "ytick.color": MUTED,
    "text.color": TITLE, "grid.color": "#d8dee4", "grid.linewidth": 0.6,
    "font.family": "DejaVu Sans", "figure.dpi": 140,
})


# ── Data ─────────────────────────────────────────────────────────────────────
def load_data():
    master_csv = ANNOUNCEMENTS_DIR / "all_companies_summary.csv"
    for path, step in [(MINUTE_CSV, "02_collect_minute_data.py"),
                       (master_csv, "04_announcement_event_study.py")]:
        if not path.exists():
            raise SystemExit(f"{path} not found. Run {step} first.")
    minute = pd.read_csv(MINUTE_CSV, parse_dates=["datetime"])
    daily = (minute.groupby(minute["datetime"].dt.normalize())["close"].last()
             .rename_axis("date").reset_index())
    master = pd.read_csv(master_csv, parse_dates=["Date"]).sort_values("Date")
    print(f"Master data: {len(master):,} events, {master['Company'].nunique()} companies, "
          f"{master['Date'].min().date()} -> {master['Date'].max().date()} "
          f"(UP {(master['Direction'] == 'UP').sum()}, DOWN {(master['Direction'] == 'DOWN').sum()})")
    return daily, master


CARD_PAD = 48       # px of white space around every chart, so all images share the same margin
CARD_RADIUS = 36    # px corner radius
CARD_BORDER = (208, 215, 222, 255)   # EDGE as RGBA


def round_card(path) -> None:
    """Pad the saved chart with white, round its corners (transparent outside) and add a thin border."""
    chart = Image.open(path).convert("RGBA")
    w, h = chart.width + 2 * CARD_PAD, chart.height + 2 * CARD_PAD
    card = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    card.paste(chart, (CARD_PAD, CARD_PAD))

    # draw the mask and border at 4x and scale down, for smooth anti-aliased curves
    k = 4
    mask = Image.new("L", (w * k, h * k), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * k - 1, h * k - 1), CARD_RADIUS * k, fill=255)
    border = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle((0, 0, w * k - 1, h * k - 1), CARD_RADIUS * k,
                                             outline=CARD_BORDER, width=2 * k)
    card.putalpha(mask.resize((w, h), Image.LANCZOS))
    card.alpha_composite(border.resize((w, h), Image.LANCZOS))
    card.save(path, optimize=True)


def save(fig, name: str) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    path = FIGURES_DIR / f"{name}.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", pad_inches=0.15, facecolor=BG)
    round_card(path)
    if "--show" in sys.argv:
        plt.show()
    plt.close(fig)
    print(f"Saved {path.name}")


def date_axis(ax) -> None:
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    plt.setp(ax.get_xticklabels(), rotation=45)


def daily_announcement_counts(master: pd.DataFrame) -> pd.DataFrame:
    return master.groupby("Date").size().rename("count").rename_axis("date").reset_index()


# ── Charts ───────────────────────────────────────────────────────────────────
def v1_timeline(daily, master):
    fig, ax = plt.subplots(figsize=(18, 7))
    ax.plot(daily["date"], daily["close"], color=NVDA_GREEN, linewidth=1.2, zorder=2)
    ax.fill_between(daily["date"], daily["close"], alpha=0.08, color=NVDA_GREEN, zorder=1)
    for _, row in master.iterrows():
        ax.axvline(row["Date"], color=COMPANY_COLORS.get(row["Company"], "#888"),
                   alpha=0.35, linewidth=0.7, zorder=3)
    ax.legend(handles=[mpatches.Patch(color=c, label=n) for n, c in COMPANY_COLORS.items()],
              loc="upper left", ncol=3, fontsize=6.5, framealpha=0.2,
              labelcolor=TITLE, facecolor=BG, edgecolor=EDGE)
    ax.set_title("NVDA Stock Price vs All AI Company Announcements (Nov 2022 – May 2026)",
                 fontsize=13, pad=14, color=TITLE)
    ax.set_xlabel("Date")
    ax.set_ylabel("NVDA Price (USD)")
    ax.yaxis.set_major_formatter(ticker.FormatStrFormatter("$%.0f"))
    ax.grid(True, axis="y", alpha=0.4)
    date_axis(ax)
    save(fig, "viz_V1_timeline_all_announcements")


def v2_avg_per_company(master):
    avg = master.groupby("Company")["Pct_Change_%"].mean().sort_values()
    fig, ax = plt.subplots(figsize=(13, 8))
    bars = ax.barh(avg.index, avg.values, color=[DOWN if v < 0 else NVDA_GREEN for v in avg],
                   alpha=0.85, height=0.65, zorder=3)
    for bar, val in zip(bars, avg.values):
        ax.text(val + (0.02 if val >= 0 else -0.02), bar.get_y() + bar.get_height() / 2,
                f"{val:+.2f}%", va="center", ha="left" if val >= 0 else "right",
                fontsize=8, color=TITLE)
    ax.axvline(0, color=MUTED, linewidth=0.8, linestyle="--", zorder=2)
    ax.set_title("Average NVDA % Price Change on AI Announcement Days\n(by Company)",
                 fontsize=12, pad=12, color=TITLE)
    ax.set_xlabel("Average Daily % Change in NVDA Stock")
    ax.set_xlim(avg.min() - 0.5, avg.max() + 0.5)
    ax.grid(True, axis="x", alpha=0.3, zorder=0)
    save(fig, "viz_V2_avg_pct_per_company")


def v3_up_vs_down(master):
    counts = (master.groupby(["Company", "Direction"]).size().unstack(fill_value=0)
              .reindex(columns=["UP", "DOWN"], fill_value=0).sort_index())
    x = np.arange(len(counts))
    fig, ax = plt.subplots(figsize=(14, 8))
    ax.bar(x, counts["UP"], 0.55, label="UP days", color=UP, alpha=0.85, zorder=3)
    ax.bar(x, counts["DOWN"], 0.55, bottom=counts["UP"], label="DOWN days",
           color=DOWN, alpha=0.85, zorder=3)
    for i, (u, d) in enumerate(zip(counts["UP"], counts["DOWN"])):
        if u + d:
            ax.text(i, u + d + 0.2, f"{u / (u + d):.0%}↑", ha="center", fontsize=7.5, color=MUTED)
    ax.set_xticks(x)
    ax.set_xticklabels(counts.index, rotation=45, ha="right", fontsize=8)
    ax.set_title("NVDA UP vs DOWN Days on AI Announcement Days\n"
                 "(by Company — % shows fraction that were UP days)",
                 fontsize=12, pad=12, color=TITLE)
    ax.set_ylabel("Number of Announcement Days")
    ax.legend(fontsize=9, facecolor=BG, edgecolor=EDGE, labelcolor=TITLE)
    ax.grid(True, axis="y", alpha=0.3, zorder=0)
    save(fig, "viz_V3_up_vs_down_stacked")


def v4_scatter(master):
    fig, ax = plt.subplots(figsize=(18, 8))
    ax.axhline(0, color=MUTED, linewidth=0.7, linestyle="--", zorder=2, alpha=0.6)
    for company, sub in master.groupby("Company", sort=False):
        ax.scatter(sub["Date"], sub["Pct_Change_%"], label=company,
                   color=COMPANY_COLORS.get(company, "#888"), alpha=0.75, s=45,
                   edgecolors="none", zorder=4)
    extremes = pd.concat([master.nlargest(3, "Pct_Change_%"), master.nsmallest(3, "Pct_Change_%")])
    for _, row in extremes.iterrows():
        ax.annotate(f"{row['Company']}\n{row['Announcement'][:34]}…\n{row['Pct_Change_%']:+.1f}%",
                    xy=(row["Date"], row["Pct_Change_%"]),
                    xytext=(15, 15 if row["Pct_Change_%"] > 0 else -35),
                    textcoords="offset points", fontsize=7, color=TITLE,
                    arrowprops=dict(arrowstyle="->", color=MUTED, lw=0.7),
                    bbox=dict(boxstyle="round,pad=0.2", facecolor=PANEL,
                              edgecolor=EDGE, alpha=0.95))
    ax.set_title("NVDA Daily % Change on Every AI Announcement Day\n(Each dot = one announcement event)",
                 fontsize=12, pad=12, color=TITLE)
    ax.set_xlabel("Date")
    ax.set_ylabel("NVDA % Change on that Day")
    ax.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.1f%%"))
    ax.grid(True, alpha=0.25, zorder=0)
    ax.legend(loc="upper left", fontsize=6.5, ncol=2, facecolor=BG,
              edgecolor=EDGE, labelcolor=TITLE, framealpha=0.3)
    date_axis(ax)
    save(fig, "viz_V4_scatter_all_events")


def v5_heatmap(master):
    pivot = (master.assign(Year=master["Date"].dt.year)
             .pivot_table(index="Company", columns="Year", values="Pct_Change_%", aggfunc="mean"))
    pivot = pivot.loc[pivot.mean(axis=1).sort_values(ascending=False).index]
    limit = np.nanmax(np.abs(pivot.values))
    fig, ax = plt.subplots(figsize=(11, 9))
    ax.set_facecolor(PANEL)
    im = ax.imshow(pivot.values, cmap="RdYlGn", vmin=-limit, vmax=limit, aspect="auto")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index, fontsize=8)
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            val = pivot.values[i, j]
            if not np.isnan(val):
                ax.text(j, i, f"{val:+.2f}%", ha="center", va="center", fontsize=7.5,
                        color="black" if abs(val) < limit * 0.6 else "white")
    cbar = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
    cbar.set_label("Avg NVDA % change")
    ax.set_title("Average NVDA % Change on Announcement Days\n(Company x Year, blank = no events)",
                 fontsize=12, pad=12, color=TITLE)
    save(fig, "viz_V5_heatmap_company_year")


def v6_boxplot(master):
    order = master.groupby("Company")["Pct_Change_%"].median().sort_values().index.tolist()
    fig, ax = plt.subplots(figsize=(15, 8))
    bp = ax.boxplot([master.loc[master["Company"] == c, "Pct_Change_%"].values for c in order],
                    patch_artist=True, showfliers=True,
                    medianprops=dict(color=TITLE, linewidth=1.5),
                    whiskerprops=dict(color=MUTED, linewidth=0.8),
                    capprops=dict(color=MUTED, linewidth=0.8),
                    flierprops=dict(marker="o", markersize=3, alpha=0.5, linestyle="none"))
    for patch, company in zip(bp["boxes"], order):
        color = COMPANY_COLORS.get(company, "#888")
        patch.set_facecolor(color)
        patch.set_alpha(0.6)
        patch.set_edgecolor(color)
    ax.axhline(0, color=DOWN, linewidth=0.8, linestyle="--", alpha=0.7, zorder=2)
    ax.set_xticks(range(1, len(order) + 1))
    ax.set_xticklabels(order, rotation=45, ha="right", fontsize=8)
    ax.set_title("Distribution of NVDA % Changes on Announcement Days\n"
                 "(Box = interquartile range, line = median, dots = outliers)",
                 fontsize=12, pad=12, color=TITLE)
    ax.set_ylabel("NVDA % Change on Announcement Day")
    ax.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.1f%%"))
    ax.grid(True, axis="y", alpha=0.25, zorder=0)
    save(fig, "viz_V6_boxplot_distribution")


def v7_rolling_density(daily, master):
    calendar = pd.DataFrame({"date": pd.date_range(daily["date"].min(), daily["date"].max(), freq="D")})
    calendar = calendar.merge(daily_announcement_counts(master), on="date", how="left").fillna(0)
    calendar["rolling_90d"] = calendar["count"].rolling(90, min_periods=1).sum()
    merged = daily.merge(calendar[["date", "rolling_90d"]], on="date", how="left").fillna(0)

    fig, ax1 = plt.subplots(figsize=(17, 6))
    ax1.plot(merged["date"], merged["close"], color=NVDA_GREEN, linewidth=1.3,
             label="NVDA Price", zorder=3)
    ax1.fill_between(merged["date"], merged["close"], alpha=0.06, color=NVDA_GREEN)
    ax1.set_ylabel("NVDA Close Price (USD)", color=NVDA_GREEN)
    ax1.tick_params(axis="y", labelcolor=NVDA_GREEN)
    ax1.yaxis.set_major_formatter(ticker.FormatStrFormatter("$%.0f"))
    ax2 = ax1.twinx()
    ax2.fill_between(merged["date"], merged["rolling_90d"], alpha=0.3, color="#3b82f6", zorder=2)
    ax2.plot(merged["date"], merged["rolling_90d"], color="#3b82f6", linewidth=1.0,
             label="AI Announcements\n(rolling 90-day count)", zorder=3)
    ax2.set_ylabel("AI Announcements (rolling 90-day count)", color="#3b82f6")
    ax2.tick_params(axis="y", labelcolor="#3b82f6")
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=9, facecolor=BG,
               edgecolor=EDGE, labelcolor=TITLE)
    ax1.set_title("NVDA Stock Price vs Rolling 90-Day AI Announcement Frequency\n"
                  "(Does announcement density correlate with NVDA price surges?)",
                  fontsize=12, pad=12, color=TITLE)
    ax1.grid(True, alpha=0.2, zorder=0)
    date_axis(ax1)
    save(fig, "viz_V7_rolling_density_vs_price")


def v8_geography(master):
    stats = (master.groupby(["Geography", "Company"])["Pct_Change_%"]
             .agg(["mean", "std", "count"]).reset_index())
    fig, axes = plt.subplots(1, 4, figsize=(18, 7))
    for ax, geo in zip(axes, GEO_COLORS):
        sub = stats[stats["Geography"] == geo].sort_values("mean")
        if sub.empty:
            ax.set_visible(False)
            continue
        bars = ax.barh(sub["Company"], sub["mean"],
                       color=[DOWN if v < 0 else GEO_COLORS[geo] for v in sub["mean"]],
                       alpha=0.8, height=0.6, zorder=3)
        sem = (sub["std"] / np.sqrt(sub["count"])).fillna(0)
        ax.errorbar(sub["mean"], range(len(sub)), xerr=sem, fmt="none", color=MUTED,
                    capsize=3, linewidth=0.8, zorder=4)
        for bar, val in zip(bars, sub["mean"]):
            # value sits just above the bar, clear of the error bar
            ax.text(val / 2, bar.get_y() + bar.get_height() + 0.04,
                    f"{val:+.2f}%", va="bottom", ha="center", fontsize=7.5, color=TITLE)
        ax.set_ylim(-0.6, len(sub) - 0.15)  # headroom for the value label above the top bar
        ax.axvline(0, color=MUTED, linewidth=0.7, linestyle="--", zorder=2)
        ax.set_title(geo, fontsize=11, color=GEO_COLORS[geo], pad=8)
        ax.set_xlabel("Avg NVDA %Δ", fontsize=8)
        ax.grid(True, axis="x", alpha=0.25, zorder=0)
        ax.tick_params(axis="y", labelsize=7.5)
    fig.suptitle("NVDA % Change on Announcement Days — Grouped by Geography\n"
                 "(Error bars = standard error of mean)", fontsize=12, y=1.02, color=TITLE)
    save(fig, "viz_V8_geography_grouped")


def v9_cumulative(daily, master):
    daily = daily.sort_values("date").copy()
    daily["cumulative_return"] = (daily["close"] / daily["close"].iloc[0] - 1) * 100
    counts = daily_announcement_counts(master).sort_values("date")
    counts["cumulative_events"] = counts["count"].cumsum()

    fig, ax1 = plt.subplots(figsize=(16, 6))
    ax1.plot(daily["date"], daily["cumulative_return"], color=NVDA_GREEN, linewidth=1.5,
             label="NVDA Cumulative Return (%)", zorder=3)
    ax1.fill_between(daily["date"], daily["cumulative_return"], alpha=0.07, color=NVDA_GREEN)
    ax1.axhline(0, color=MUTED, linewidth=0.5, linestyle="--")
    ax1.set_ylabel("NVDA Cumulative Return (%) from Nov 2022", color=NVDA_GREEN)
    ax1.tick_params(axis="y", labelcolor=NVDA_GREEN)
    ax1.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.0f%%"))
    ax2 = ax1.twinx()
    ax2.step(counts["date"], counts["cumulative_events"], color="#f59e0b", linewidth=1.2,
             label="Cumulative AI Announcements", where="post", zorder=3)
    ax2.set_ylabel("Cumulative AI Announcement Events", color="#f59e0b")
    ax2.tick_params(axis="y", labelcolor="#f59e0b")
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=9, facecolor=BG,
               edgecolor=EDGE, labelcolor=TITLE, framealpha=0.3)
    ax1.set_title("NVDA Cumulative Return vs Cumulative AI Announcement Events\n(Nov 2022 → May 2026)",
                  fontsize=12, pad=12, color=TITLE)
    ax1.grid(True, alpha=0.2, zorder=0)
    date_axis(ax1)
    save(fig, "viz_V9_cumulative_return_vs_events")


def v10_extremes(master):
    extremes = pd.concat([master.nlargest(10, "Pct_Change_%"),
                          master.nsmallest(10, "Pct_Change_%")]).sort_values("Pct_Change_%")
    values = extremes["Pct_Change_%"].values
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.barh(range(len(values)), values, color=[DOWN if v < 0 else UP for v in values],
            alpha=0.85, height=0.7, zorder=3)
    for i, (val, (_, row)) in enumerate(zip(values, extremes.iterrows())):
        ann = row["Announcement"]
        short = ann[:45] + "…" if len(ann) > 45 else ann
        # label on the empty side of the zero line so it never overlaps the bar or the y labels
        ax.text(-0.2 if val >= 0 else 0.2, i, f"{val:+.2f}%  •  {short}",
                va="center", ha="right" if val >= 0 else "left", fontsize=8, color=TITLE)
    ax.set_yticks(range(len(values)))
    ax.set_yticklabels([f"{r['Date']:%d %b %Y}\n{r['Company'][:18]}" for _, r in extremes.iterrows()],
                       fontsize=8)
    ax.axvline(0, color=MUTED, linewidth=0.8, linestyle="--", zorder=2, alpha=0.7)
    ax.set_title("Top 10 Biggest NVDA UP Days & Top 10 Biggest DOWN Days\n"
                 "on AI Announcement Days (Nov 2022 – May 2026)", fontsize=12, pad=12, color=TITLE)
    ax.set_xlabel("NVDA % Change on That Day")
    ax.xaxis.set_major_formatter(ticker.FormatStrFormatter("%.1f%%"))
    ax.grid(True, axis="x", alpha=0.25, zorder=0)
    save(fig, "viz_V10_extreme_events")


def main() -> None:
    daily, master = load_data()
    v1_timeline(daily, master)
    v2_avg_per_company(master)
    v3_up_vs_down(master)
    v4_scatter(master)
    v5_heatmap(master)
    v6_boxplot(master)
    v7_rolling_density(daily, master)
    v8_geography(master)
    v9_cumulative(daily, master)
    v10_extremes(master)


if __name__ == "__main__":
    main()
