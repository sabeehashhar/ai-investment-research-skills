#!/usr/bin/env python3
"""
run_asset_correlation_analysis.py

Compute the correlation matrix, rolling pairwise correlations, and ranked pairs
for a list of assets.
Prints a single JSON object to stdout. Errors go to stderr.

Usage:
    python run_asset_correlation_analysis.py \
        --tickers AAPL,MSFT,BND,GLD \
        --lookback 5y \
        --rolling-window 3 \
        --return-frequency monthly
"""

import argparse
import json
import sys
from datetime import datetime
from itertools import combinations

import numpy as np
import pandas as pd
import yfinance as yf


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def resolve_start_date(lookback: str) -> str:
    """Resolve a lookback string to a start date."""
    end = datetime.today()
    unit = lookback[-1].lower()
    value = int(lookback[:-1])
    if unit == "y":
        start = end.replace(year=end.year - value)
    elif unit == "m":
        total_months = end.month - value
        year_delta = total_months // 12
        month = total_months % 12
        if month <= 0:
            month += 12
            year_delta -= 1
        start = end.replace(year=end.year + year_delta, month=month)
    else:
        raise ValueError(f"Unsupported lookback: {lookback}")
    return start.strftime("%Y-%m-%d")


def download_prices(tickers: list[str], start: str, end: str) -> pd.DataFrame:
    """Download adjusted close prices."""
    raw = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    if isinstance(raw.columns, pd.MultiIndex):
        prices = raw["Close"]
    else:
        prices = raw[["Close"]] if "Close" in raw.columns else raw
    if isinstance(prices, pd.Series):
        prices = prices.to_frame(name=tickers[0])
    return prices.ffill().dropna(how="all")


def interpret_correlation(c: float) -> str:
    """Return a qualitative label for a correlation value."""
    abs_c = abs(c)
    sign = "" if c >= 0 else " negative"
    if abs_c >= 0.8:
        label = "very high"
    elif abs_c >= 0.6:
        label = "high"
    elif abs_c >= 0.3:
        label = "moderate"
    elif abs_c >= 0.1:
        label = "low"
    else:
        label = "negligible"
    return label + sign


def rolling_correlations(returns: pd.DataFrame, window: int) -> dict[str, dict]:
    """Compute rolling Pearson correlations for all pairs."""
    tickers = list(returns.columns)
    result = {}
    for t1, t2 in combinations(sorted(tickers), 2):
        pair_key = f"{t1}/{t2}"
        roll_corr = returns[t1].rolling(window).corr(returns[t2]).dropna()
        result[pair_key] = {
            str(k.date()): round(float(v), 6)
            for k, v in roll_corr.items()
            if not np.isnan(v)
        }
    return result


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Asset correlation analysis.")
    parser.add_argument("--tickers", required=True)
    parser.add_argument("--lookback", default="5y")
    parser.add_argument("--rolling-window", type=int, default=3, help="Rolling window in months")
    parser.add_argument("--return-frequency", default="monthly", choices=["daily", "monthly"])
    args = parser.parse_args()

    tickers = [t.strip().upper() for t in args.tickers.split(",")]

    if len(tickers) < 2:
        print(json.dumps({"error": "At least 2 tickers are required."}), file=sys.stderr)
        sys.exit(1)

    end_str = datetime.today().strftime("%Y-%m-%d")
    try:
        start_str = resolve_start_date(args.lookback)
    except ValueError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)

    # Download
    try:
        prices_daily = download_prices(tickers, start_str, end_str)
    except Exception as e:
        print(json.dumps({"error": f"Download failed: {e}"}), file=sys.stderr)
        sys.exit(1)

    # Resample
    if args.return_frequency == "monthly":
        prices = prices_daily.resample("ME").last()
    else:
        prices = prices_daily

    # Filter tickers with enough data
    tickers_with_data = [t for t in tickers if t in prices.columns and prices[t].notna().sum() > args.rolling_window]
    tickers_dropped = [t for t in tickers if t not in tickers_with_data]

    if tickers_dropped:
        print(json.dumps({"warning": f"Dropped tickers with insufficient data: {tickers_dropped}"}), file=sys.stderr)

    if len(tickers_with_data) < 2:
        print(json.dumps({"error": "Fewer than 2 tickers have sufficient data."}), file=sys.stderr)
        sys.exit(1)

    prices = prices[tickers_with_data]
    returns = prices.pct_change().dropna(how="all")

    # Full-period correlation matrix
    corr_df = returns.corr(method="pearson").round(6)
    corr_matrix = {
        row: {col: float(corr_df.loc[row, col]) for col in corr_df.columns}
        for row in corr_df.index
    }

    # Ranked pairs
    pairs = list(combinations(sorted(tickers_with_data), 2))
    pair_corrs = []
    for t1, t2 in pairs:
        if t1 in corr_df.index and t2 in corr_df.columns:
            c = float(corr_df.loc[t1, t2])
            pair_corrs.append({
                "pair": f"{t1}/{t2}",
                "correlation": round(c, 6),
                "interpretation": interpret_correlation(c),
            })

    pair_corrs_sorted = sorted(pair_corrs, key=lambda x: x["correlation"], reverse=True)
    top_correlated = pair_corrs_sorted[:min(5, len(pair_corrs_sorted))]
    bottom_correlated = pair_corrs_sorted[-min(5, len(pair_corrs_sorted)):][::-1]

    # Mean / median pairwise correlation (upper triangle)
    upper_values = [p["correlation"] for p in pair_corrs]
    mean_corr = float(np.mean(upper_values)) if upper_values else 0.0
    median_corr = float(np.median(upper_values)) if upper_values else 0.0

    # Rolling correlations
    roll_corrs = rolling_correlations(returns, args.rolling_window)

    # Actual dates
    actual_start = str(returns.index[0].date()) if len(returns) > 0 else start_str
    actual_end = str(returns.index[-1].date()) if len(returns) > 0 else end_str

    output = {
        "correlation_matrix": corr_matrix,
        "rolling_correlations": roll_corrs,
        "top_correlated_pairs": top_correlated,
        "bottom_correlated_pairs": bottom_correlated,
        "mean_pairwise_correlation": round(mean_corr, 6),
        "median_pairwise_correlation": round(median_corr, 6),
        "tickers_used": tickers_with_data,
        "tickers_dropped": tickers_dropped,
        "lookback_period": args.lookback,
        "start_date": actual_start,
        "end_date": actual_end,
        "return_frequency": args.return_frequency,
        "rolling_window_months": args.rolling_window,
        "n_observations": len(returns),
    }

    print(json.dumps(output, default=str))


if __name__ == "__main__":
    main()
