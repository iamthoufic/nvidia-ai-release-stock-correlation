"""
Before ChatGPT — Step 2: exploratory & statistical analysis of NVDA daily data.

Input : before_gpt/data/NVDA_IPO_to_ChatGPT.csv  (created by 01_collect_daily_data.py)

Steps:
    1. Load and inspect
    2. Data-quality checks (missing values, duplicates, calendar gaps)
    3. Handle missing values intentionally
    4. Descriptive statistics + annualised return / volatility
    5. Distribution shape (skewness, kurtosis, Jarque-Bera)
    6. Outlier / extreme-move detection (> 3 sigma)
    7. Stationarity check (Augmented Dickey-Fuller)

Run:
    python before_gpt/02_exploratory_analysis.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.tsa.stattools import adfuller

CSV_PATH = Path(__file__).resolve().parent / "data" / "NVDA_IPO_to_ChatGPT.csv"
TRADING_DAYS = 252


def section(title: str) -> None:
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


# ── 1. Load and initial inspection ───────────────────────────────────────────
def load(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Date"])
    df = df.sort_values("Date").reset_index(drop=True)
    section("1. Load and initial inspection")
    print("Shape:", df.shape)
    print("\nColumn types:\n", df.dtypes)
    print("\nDate range:", df["Date"].min().date(), "->", df["Date"].max().date())
    print("\nFirst rows:\n", df.head())
    print("\nLast rows:\n", df.tail())
    return df


# ── 2. Data-quality checks ───────────────────────────────────────────────────
def quality_checks(df: pd.DataFrame) -> None:
    section("2. Data quality checks")
    print("Missing values per column:\n", df.isna().sum(), "\n")
    print("Duplicate dates:", df["Date"].duplicated().sum())
    # Large gaps between trading days can signal market halts or bad data
    gaps = df["Date"].diff().dt.days
    print("\nLargest gaps between consecutive rows (days):")
    print(df.assign(days_since_prev=gaps).nlargest(5, "days_since_prev")[["Date", "days_since_prev"]])


# ── 3. Handle missing values ─────────────────────────────────────────────────
def clean_returns(df: pd.DataFrame) -> pd.DataFrame:
    """Only the first row has no return -> drop it for return-based stats.
    Rolling features keep their leading NaNs (legitimately undefined)."""
    section("3. Handle missing values")
    for col in ["Daily_Return", "Log_Return", "Volatility_20d"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    returns_df = df.dropna(subset=["Daily_Return"]).copy()
    print("Rows with valid returns:", len(returns_df))
    return returns_df


# ── 4. Descriptive statistics ────────────────────────────────────────────────
def descriptive_stats(df: pd.DataFrame, returns_df: pd.DataFrame) -> None:
    section("4. Descriptive statistics")
    price_cols = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]
    return_cols = ["Daily_Return", "Log_Return"]
    print("Price & volume summary:")
    print(df[price_cols].describe().round(4))
    print("\nReturn summary:")
    print(returns_df[return_cols].describe().round(6))

    mean_daily = returns_df["Daily_Return"].mean()
    std_daily = returns_df["Daily_Return"].std()
    print(f"\nAnnualized mean return: {mean_daily * TRADING_DAYS:.2%}")
    print(f"Annualized volatility:  {std_daily * np.sqrt(TRADING_DAYS):.2%}")


# ── 5. Distribution shape ────────────────────────────────────────────────────
def distribution_shape(returns: pd.Series) -> None:
    section("5. Distribution shape (returns are rarely normal)")
    print(f"Skewness: {stats.skew(returns):.3f}")                 # ~0 = symmetric
    print(f"Kurtosis (excess): {stats.kurtosis(returns):.3f}")    # >0 = fat tails
    _, jb_p = stats.jarque_bera(returns)
    verdict = "NOT normal" if jb_p < 0.05 else "cannot reject normal"
    print(f"Jarque-Bera p-value: {jb_p:.2e}  -> {verdict}")


# ── 6. Outlier detection ─────────────────────────────────────────────────────
def extreme_moves(returns_df: pd.DataFrame, n_sigma: float = 3.0) -> pd.DataFrame:
    section(f"6. Extreme-move detection (> {n_sigma:g} sigma)")
    r = returns_df["Daily_Return"]
    mu, sigma = r.mean(), r.std()
    returns_df["is_outlier"] = (r - mu).abs() > n_sigma * sigma
    outliers = returns_df[returns_df["is_outlier"]]
    print(f"Extreme-move days: {len(outliers)}")
    print("\nTop 10 up-moves:")
    print(outliers.nlargest(10, "Daily_Return")[["Date", "Daily_Return", "Volume"]])
    print("\nTop 10 down-moves:")
    print(outliers.nsmallest(10, "Daily_Return")[["Date", "Daily_Return", "Volume"]])
    return outliers


# ── 7. Stationarity ──────────────────────────────────────────────────────────
def adf_report(series: pd.Series, name: str) -> None:
    stat, p, *_ = adfuller(series.dropna())
    verdict = "STATIONARY" if p < 0.05 else "NON-stationary"
    print(f"{name:15s} ADF stat={stat:8.3f}  p={p:.4f}  -> {verdict}")


def main() -> None:
    if not CSV_PATH.exists():
        raise SystemExit(f"{CSV_PATH} not found. Run 01_collect_daily_data.py first.")
    df = load(CSV_PATH)
    quality_checks(df)
    returns_df = clean_returns(df)
    descriptive_stats(df, returns_df)
    distribution_shape(returns_df["Daily_Return"].dropna())
    extreme_moves(returns_df)
    section("7. Stationarity - the key check before correlation")
    adf_report(df["Adj Close"], "Adj Close")
    adf_report(returns_df["Daily_Return"], "Daily_Return")


if __name__ == "__main__":
    main()
