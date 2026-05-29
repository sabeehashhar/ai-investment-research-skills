#!/usr/bin/env python3
"""
run_portfolio_risk_analytics.py

Compute a full risk profile for a multi-asset portfolio.
Prints a single JSON object to stdout. Errors go to stderr.

Usage:
    python run_portfolio_risk_analytics.py \
        --tickers AAPL,MSFT,BND \
        --weights 0.4,0.4,0.2 \
        --lookback 3y \
        --benchmark SPY \
        --confidence-levels 0.95,0.99

Environment variables:
    FRED_API_KEY  — optional; if set, fetches the current 3-month T-bill rate from FRED.
                    Falls back to 0.045 if not set or if FRED call fails.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import yfinance as yf


# ---------------------------------------------------------------------------
# Helpers: date resolution
# ---------------------------------------------------------------------------

def resolve_start_date(lookback: str, end_date: datetime) -> datetime:
    """Convert a lookback string like '3y' to a start datetime."""
    unit = lookback[-1].lower()
    value = int(lookback[:-1])
    if unit == "y":
        return end_date.replace(year=end_date.year - value)
    elif unit == "m":
        total_months = end_date.month - value
        year_delta = total_months // 12
        month = total_months % 12
        if month <= 0:
            month += 12
            year_delta -= 1
        return end_date.replace(year=end_date.year + year_delta, month=month)
    else:
        raise ValueError(f"Unsupported lookback format: {lookback}")


# ---------------------------------------------------------------------------
# Helpers: data download
# ---------------------------------------------------------------------------

def download_monthly_prices(tickers: list[str], start: str, end: str) -> pd.DataFrame:
    """Download adjusted close prices and resample to month-end."""
    raw = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    if isinstance(raw.columns, pd.MultiIndex):
        prices = raw["Close"]
    else:
        prices = raw[["Close"]] if "Close" in raw.columns else raw
    prices = prices.ffill().dropna(how="all")
    return prices.resample("ME").last()


# ---------------------------------------------------------------------------
# Helpers: portfolio construction
# ---------------------------------------------------------------------------

def build_portfolio_returns(
    monthly_prices: pd.DataFrame,
    tickers: list[str],
    weights: list[float],
) -> pd.Series:
    """Compute buy-and-hold portfolio monthly returns (no rebalancing here)."""
    prices = monthly_prices[tickers].copy()
    asset_returns = prices.pct_change().dropna()
    w = np.array(weights) / sum(weights)
    port_ret = asset_returns.dot(w)
    return port_ret.rename("portfolio")


# ---------------------------------------------------------------------------
# Helpers: risk metrics
# ---------------------------------------------------------------------------

def historical_var(returns: pd.Series, confidence: float) -> float:
    """Historical VaR at given confidence level (negative value)."""
    return float(np.percentile(returns, (1 - confidence) * 100))


def historical_cvar(returns: pd.Series, confidence: float) -> float:
    """Historical CVaR (Expected Shortfall) at given confidence level (negative)."""
    var = historical_var(returns, confidence)
    tail = returns[returns <= var]
    return float(tail.mean()) if len(tail) > 0 else var


def compute_max_drawdown_stats(returns: pd.Series) -> dict:
    """Compute max drawdown and timing statistics."""
    cum = (1 + returns).cumprod()
    rolling_max = cum.cummax()
    drawdowns = cum / rolling_max - 1

    trough_idx = drawdowns.idxmin()
    max_dd = float(drawdowns.min())

    # Find the peak before the trough
    pre_trough = cum[:trough_idx]
    peak_idx = pre_trough.idxmax()

    # Find recovery (first date after trough where cum >= rolling_max at trough)
    peak_value = float(cum[peak_idx])
    post_trough = cum[trough_idx:]
    recovery_mask = post_trough >= peak_value
    recovery_idx = post_trough[recovery_mask].index[0] if recovery_mask.any() else None

    duration_days = (trough_idx - peak_idx).days
    recovery_days = (recovery_idx - trough_idx).days if recovery_idx else None

    return {
        "max_drawdown": round(max_dd, 6),
        "max_drawdown_start": str(peak_idx.date()),
        "max_drawdown_trough": str(trough_idx.date()),
        "max_drawdown_end": str(recovery_idx.date()) if recovery_idx else None,
        "max_drawdown_duration_days": duration_days,
        "max_drawdown_recovery_days": recovery_days,
        "drawdown_series": {str(k.date()): round(float(v), 6) for k, v in drawdowns.items()},
    }


def compute_beta(port_returns: pd.Series, bench_returns: pd.Series) -> float:
    """OLS beta of portfolio vs benchmark."""
    aligned = pd.DataFrame({"port": port_returns, "bench": bench_returns}).dropna()
    if len(aligned) < 3:
        return None
    cov = np.cov(aligned["port"], aligned["bench"])
    bench_var = cov[1, 1]
    if bench_var == 0:
        return None
    return round(float(cov[0, 1] / bench_var), 6)


def rolling_annualised_vol(returns: pd.Series, window: int = 12) -> pd.Series:
    """Rolling annualised volatility from monthly returns."""
    return (returns.rolling(window).std() * np.sqrt(12)).dropna()


def correlation_matrix(monthly_prices: pd.DataFrame, tickers: list[str]) -> dict:
    """Compute pairwise Pearson correlation matrix for individual tickers."""
    prices = monthly_prices[tickers].copy()
    returns = prices.pct_change().dropna()
    corr = returns.corr().round(4)
    return {row: {col: float(corr.loc[row, col]) for col in corr.columns} for row in corr.index}


def fetch_risk_free_rate() -> tuple[float, str]:
    """Try to fetch the 3-month T-bill rate from FRED. Returns (rate_annual, source)."""
    api_key = os.environ.get("FRED_API_KEY")
    if not api_key:
        return 0.045, "default (no FRED_API_KEY set)"
    try:
        from fredapi import Fred
        fred = Fred(api_key=api_key)
        series = fred.get_series("DTB3")
        latest = float(series.dropna().iloc[-1]) / 100.0
        return latest, "FRED DTB3"
    except Exception as e:
        print(json.dumps({"warning": f"FRED fetch failed: {e}. Using default 4.5%."}), file=sys.stderr)
        return 0.045, "default (FRED fetch failed)"


def series_to_dict(s: pd.Series) -> dict:
    return {str(k.date()): round(float(v), 6) for k, v in s.items()}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Portfolio risk analytics.")
    parser.add_argument("--tickers", required=True)
    parser.add_argument("--weights", required=True)
    parser.add_argument("--lookback", default="3y", help="Lookback period, e.g. 3y, 5y, 1y")
    parser.add_argument("--start-date", default=None, help="Explicit start date YYYY-MM-DD (overrides --lookback)")
    parser.add_argument("--benchmark", default="SPY")
    parser.add_argument("--confidence-levels", default="0.95,0.99")
    parser.add_argument("--rolling-window", type=int, default=12)
    args = parser.parse_args()

    tickers = [t.strip().upper() for t in args.tickers.split(",")]
    weights = [float(w.strip()) for w in args.weights.split(",")]
    confidence_levels = [float(c.strip()) for c in args.confidence_levels.split(",")]
    benchmark = args.benchmark.strip().upper()

    if len(tickers) != len(weights):
        print(json.dumps({"error": "Tickers and weights must have the same length."}), file=sys.stderr)
        sys.exit(1)

    # Resolve date range
    end_dt = datetime.today()
    if args.start_date:
        start_dt = datetime.strptime(args.start_date, "%Y-%m-%d")
        lookback_str = args.start_date
    else:
        start_dt = resolve_start_date(args.lookback, end_dt)
        lookback_str = args.lookback

    start_str = start_dt.strftime("%Y-%m-%d")
    end_str = end_dt.strftime("%Y-%m-%d")

    # Download data
    all_tickers = list(set(tickers + [benchmark]))
    try:
        monthly_prices = download_monthly_prices(all_tickers, start_str, end_str)
    except Exception as e:
        print(json.dumps({"error": f"Price download failed: {e}"}), file=sys.stderr)
        sys.exit(1)

    if isinstance(monthly_prices, pd.Series):
        monthly_prices = monthly_prices.to_frame(name=all_tickers[0])

    # Validate tickers
    tickers_with_data = [t for t in tickers if t in monthly_prices.columns and monthly_prices[t].notna().sum() > 1]
    tickers_dropped = [t for t in tickers if t not in tickers_with_data]
    if tickers_dropped:
        print(json.dumps({"warning": f"Dropped tickers with no data: {tickers_dropped}"}), file=sys.stderr)

    weights_final = []
    tickers_final = []
    for t, w in zip(tickers, weights):
        if t in tickers_with_data:
            tickers_final.append(t)
            weights_final.append(w)

    if not tickers_final:
        print(json.dumps({"error": "No valid ticker data found."}), file=sys.stderr)
        sys.exit(1)

    wsum = sum(weights_final)
    weights_final = [w / wsum for w in weights_final]

    # Compute portfolio returns
    port_returns = build_portfolio_returns(monthly_prices, tickers_final, weights_final)

    # Compute benchmark returns
    bench_returns = None
    if benchmark in monthly_prices.columns and monthly_prices[benchmark].notna().sum() > 1:
        bench_prices = monthly_prices[[benchmark]].dropna()
        bench_returns = bench_prices[benchmark].pct_change().dropna()

    # Align
    if bench_returns is not None:
        common = port_returns.index.intersection(bench_returns.index)
        port_returns = port_returns.loc[common]
        bench_returns = bench_returns.loc[common]

    if len(port_returns) < 2:
        print(json.dumps({"error": "Insufficient data after alignment."}), file=sys.stderr)
        sys.exit(1)

    # Risk-free rate
    rf_annual, rf_source = fetch_risk_free_rate()

    # Annualised volatility
    ann_vol = float(port_returns.std() * np.sqrt(12))
    bench_ann_vol = float(bench_returns.std() * np.sqrt(12)) if bench_returns is not None else None

    # VaR / CVaR
    var_dict = {}
    cvar_dict = {}
    bench_var_dict = {}
    bench_cvar_dict = {}
    for cl in confidence_levels:
        key = str(int(cl * 100))
        var_dict[f"var_{key}"] = round(historical_var(port_returns, cl), 6)
        cvar_dict[f"cvar_{key}"] = round(historical_cvar(port_returns, cl), 6)
        if bench_returns is not None:
            bench_var_dict[f"benchmark_var_{key}"] = round(historical_var(bench_returns, cl), 6)
            bench_cvar_dict[f"benchmark_cvar_{key}"] = round(historical_cvar(bench_returns, cl), 6)

    # Drawdown stats
    dd_stats = compute_max_drawdown_stats(port_returns)
    bench_max_dd = None
    if bench_returns is not None:
        bench_dd = compute_max_drawdown_stats(bench_returns)
        bench_max_dd = bench_dd["max_drawdown"]

    # Beta
    beta = compute_beta(port_returns, bench_returns) if bench_returns is not None else None

    # Correlation matrix
    corr_matrix = correlation_matrix(monthly_prices, tickers_final)

    # Portfolio-benchmark correlation
    port_bench_corr = None
    if bench_returns is not None:
        aligned_df = pd.DataFrame({"port": port_returns, "bench": bench_returns}).dropna()
        if len(aligned_df) > 1:
            port_bench_corr = round(float(aligned_df.corr().loc["port", "bench"]), 6)

    # Rolling volatility
    roll_vol = rolling_annualised_vol(port_returns, args.rolling_window)
    bench_roll_vol = rolling_annualised_vol(bench_returns, args.rolling_window) if bench_returns is not None else pd.Series([], dtype=float)

    # Actual date range
    actual_start = str(port_returns.index[0].date())
    actual_end = str(port_returns.index[-1].date())

    output = {
        "annualised_volatility": round(ann_vol, 6),
        "benchmark_annualised_volatility": round(bench_ann_vol, 6) if bench_ann_vol is not None else None,
        **var_dict,
        **cvar_dict,
        **bench_var_dict,
        **bench_cvar_dict,
        "max_drawdown": dd_stats["max_drawdown"],
        "max_drawdown_start": dd_stats["max_drawdown_start"],
        "max_drawdown_trough": dd_stats["max_drawdown_trough"],
        "max_drawdown_end": dd_stats["max_drawdown_end"],
        "max_drawdown_duration_days": dd_stats["max_drawdown_duration_days"],
        "max_drawdown_recovery_days": dd_stats["max_drawdown_recovery_days"],
        "benchmark_max_drawdown": bench_max_dd,
        "beta": beta,
        "correlation_matrix": corr_matrix,
        "portfolio_benchmark_correlation": port_bench_corr,
        "rolling_volatility_series": series_to_dict(roll_vol),
        "benchmark_rolling_volatility_series": series_to_dict(bench_roll_vol) if len(bench_roll_vol) > 0 else {},
        "drawdown_series": dd_stats["drawdown_series"],
        "risk_free_rate_annual": round(rf_annual, 6),
        "risk_free_rate_source": rf_source,
        "lookback_period": lookback_str,
        "start_date": actual_start,
        "end_date": actual_end,
        "n_monthly_observations": len(port_returns),
        "tickers_used": tickers_final,
        "weights_used": [round(w, 6) for w in weights_final],
        "tickers_dropped": tickers_dropped,
        "benchmark": benchmark,
    }

    print(json.dumps(output, default=str))


if __name__ == "__main__":
    main()
