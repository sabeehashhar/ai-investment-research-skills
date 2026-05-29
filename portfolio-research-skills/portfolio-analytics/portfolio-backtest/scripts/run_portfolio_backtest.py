#!/usr/bin/env python3
"""
run_portfolio_backtest.py

Backtest a multi-asset portfolio with periodic rebalancing and compare to a benchmark.
Prints a single JSON object to stdout. Errors go to stderr.

Usage:
    python run_portfolio_backtest.py \
        --tickers AAPL,MSFT,BND \
        --weights 0.4,0.4,0.2 \
        --start 2018-01-01 \
        --end 2023-12-31 \
        --rebalance monthly \
        --benchmark SPY \
        --initial-value 10000
"""

import argparse
import json
import sys
from datetime import datetime

import numpy as np
import pandas as pd
import yfinance as yf


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def download_prices(tickers: list[str], start: str, end: str) -> pd.DataFrame:
    """Download adjusted close prices for a list of tickers."""
    raw = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    if isinstance(raw.columns, pd.MultiIndex):
        prices = raw["Close"]
    else:
        prices = raw[["Close"]] if "Close" in raw.columns else raw
    prices = prices.ffill().dropna(how="all")
    return prices


def resample_to_month_end(prices: pd.DataFrame) -> pd.DataFrame:
    """Resample daily prices to month-end."""
    return prices.resample("ME").last()


def compute_portfolio_returns(
    monthly_prices: pd.DataFrame,
    tickers: list[str],
    weights: list[float],
    rebalance_freq: str,
) -> pd.Series:
    """
    Compute monthly portfolio returns with periodic rebalancing.

    rebalance_freq: 'monthly', 'quarterly', 'annual'
    Returns a pd.Series of monthly portfolio returns indexed by date.
    """
    prices = monthly_prices[tickers].copy()
    monthly_asset_returns = prices.pct_change().dropna()

    weights_arr = np.array(weights, dtype=float)
    weights_arr /= weights_arr.sum()  # normalise

    portfolio_returns = []
    dates = []

    # Determine rebalance months
    def should_rebalance(date: pd.Timestamp, idx: int) -> bool:
        if rebalance_freq == "monthly":
            return True
        elif rebalance_freq == "quarterly":
            return date.month in (1, 4, 7, 10)
        elif rebalance_freq == "annual":
            return date.month == 1
        return True

    current_weights = weights_arr.copy()

    for i, (date, row) in enumerate(monthly_asset_returns.iterrows()):
        if i == 0 or should_rebalance(date, i):
            current_weights = weights_arr.copy()

        asset_returns = row.values
        # Replace NaN asset returns with 0 (no contribution if data missing)
        asset_returns = np.where(np.isnan(asset_returns), 0.0, asset_returns)

        port_ret = float(np.dot(current_weights, asset_returns))

        # Drift weights forward
        new_values = current_weights * (1 + asset_returns)
        total = new_values.sum()
        if total > 0:
            current_weights = new_values / total

        portfolio_returns.append(port_ret)
        dates.append(date)

    return pd.Series(portfolio_returns, index=pd.DatetimeIndex(dates))


def growth_series(returns: pd.Series, initial: float = 10000.0) -> pd.Series:
    """Compute cumulative growth series from a returns series."""
    cumulative = (1 + returns).cumprod() * initial
    return cumulative


def compute_cagr(returns: pd.Series) -> float:
    """Compute CAGR from monthly returns."""
    total = (1 + returns).prod()
    n_years = len(returns) / 12.0
    if n_years <= 0:
        return 0.0
    return float(total ** (1.0 / n_years) - 1)


def compute_sharpe(returns: pd.Series, rf_monthly: float = 0.0) -> float:
    """Annualised Sharpe ratio from monthly returns."""
    excess = returns - rf_monthly
    if excess.std() == 0:
        return 0.0
    return float((excess.mean() / excess.std()) * np.sqrt(12))


def compute_sortino(returns: pd.Series, rf_monthly: float = 0.0) -> float:
    """Annualised Sortino ratio from monthly returns."""
    excess = returns - rf_monthly
    downside = excess[excess < 0]
    if len(downside) == 0 or downside.std() == 0:
        return float("inf")
    downside_dev = np.sqrt((downside ** 2).mean()) * np.sqrt(12)
    if downside_dev == 0:
        return 0.0
    return float((excess.mean() * 12) / downside_dev)


def compute_max_drawdown(returns: pd.Series) -> float:
    """Maximum peak-to-trough drawdown from monthly returns."""
    cum = (1 + returns).cumprod()
    rolling_max = cum.cummax()
    drawdowns = cum / rolling_max - 1
    return float(drawdowns.min())


def compute_annualised_vol(returns: pd.Series) -> float:
    """Annualised volatility from monthly returns."""
    return float(returns.std() * np.sqrt(12))


def series_to_dict(s: pd.Series) -> dict:
    """Convert a date-indexed Series to {YYYY-MM-DD: value} dict."""
    return {str(k.date()): round(float(v), 4) for k, v in s.items()}


def monthly_returns_table(
    port_returns: pd.Series, bench_returns: pd.Series
) -> list[dict]:
    """Build month-by-month return table."""
    result = []
    combined = pd.DataFrame(
        {"portfolio": port_returns, "benchmark": bench_returns}
    ).fillna(0)
    for date, row in combined.iterrows():
        result.append(
            {
                "year": int(date.year),
                "month": int(date.month),
                "portfolio_return": round(float(row["portfolio"]), 6),
                "benchmark_return": round(float(row["benchmark"]), 6),
            }
        )
    return result


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Portfolio backtest with rebalancing.")
    parser.add_argument("--tickers", required=True, help="Comma-separated tickers, e.g. AAPL,MSFT,BND")
    parser.add_argument("--weights", required=True, help="Comma-separated weights, e.g. 0.4,0.4,0.2")
    parser.add_argument("--start", required=True, help="Start date YYYY-MM-DD")
    parser.add_argument("--end", required=True, help="End date YYYY-MM-DD")
    parser.add_argument("--rebalance", default="monthly", choices=["monthly", "quarterly", "annual"])
    parser.add_argument("--benchmark", default="SPY")
    parser.add_argument("--initial-value", type=float, default=10000.0)
    args = parser.parse_args()

    tickers = [t.strip().upper() for t in args.tickers.split(",")]
    weights = [float(w.strip()) for w in args.weights.split(",")]

    if len(tickers) != len(weights):
        print(json.dumps({"error": "Length of tickers and weights must match."}), file=sys.stderr)
        sys.exit(1)

    weight_sum = sum(weights)
    if abs(weight_sum - 1.0) > 0.01:
        print(json.dumps({"error": f"Weights sum to {weight_sum:.4f}; must sum to 1.0 (±0.01)."}), file=sys.stderr)
        sys.exit(1)

    # Normalise weights
    weights = [w / weight_sum for w in weights]

    benchmark = args.benchmark.strip().upper()
    all_tickers = list(set(tickers + [benchmark]))

    # Download prices
    try:
        prices_daily = download_prices(all_tickers, args.start, args.end)
    except Exception as e:
        print(json.dumps({"error": f"Failed to download price data: {str(e)}"}), file=sys.stderr)
        sys.exit(1)

    # Handle single-ticker DataFrame (yfinance returns Series in some cases)
    if isinstance(prices_daily, pd.Series):
        prices_daily = prices_daily.to_frame(name=all_tickers[0])

    monthly_prices = resample_to_month_end(prices_daily)

    # Identify which portfolio tickers actually have data
    tickers_with_data = [t for t in tickers if t in monthly_prices.columns and monthly_prices[t].notna().sum() > 1]
    tickers_dropped = [t for t in tickers if t not in tickers_with_data]

    if tickers_dropped:
        print(json.dumps({"warning": f"No data for tickers: {tickers_dropped}. Dropping and renormalising."}), file=sys.stderr)

    # Renormalise weights
    weights_final = []
    tickers_final = []
    for t, w in zip(tickers, weights):
        if t in tickers_with_data:
            tickers_final.append(t)
            weights_final.append(w)

    if not tickers_final:
        print(json.dumps({"error": "No valid ticker data found for the requested period."}), file=sys.stderr)
        sys.exit(1)

    wsum = sum(weights_final)
    weights_final = [w / wsum for w in weights_final]

    # Compute portfolio returns
    port_returns = compute_portfolio_returns(
        monthly_prices, tickers_final, weights_final, args.rebalance
    )

    # Compute benchmark returns
    bench_returns = None
    if benchmark in monthly_prices.columns and monthly_prices[benchmark].notna().sum() > 1:
        bench_prices = monthly_prices[[benchmark]].dropna()
        bench_returns = bench_prices[benchmark].pct_change().dropna()
    else:
        print(json.dumps({"warning": f"Benchmark {benchmark} not found; omitting benchmark comparison."}), file=sys.stderr)
        bench_returns = pd.Series([], dtype=float)

    # Align on common dates
    if len(bench_returns) > 0:
        common_idx = port_returns.index.intersection(bench_returns.index)
        port_returns = port_returns.loc[common_idx]
        bench_returns = bench_returns.loc[common_idx]

    # Compute metrics
    port_growth = growth_series(port_returns, args.initial_value)
    bench_growth = growth_series(bench_returns, args.initial_value) if len(bench_returns) > 0 else pd.Series([], dtype=float)

    cagr = compute_cagr(port_returns)
    sharpe = compute_sharpe(port_returns)
    sortino = compute_sortino(port_returns)
    max_dd = compute_max_drawdown(port_returns)
    calmar = cagr / abs(max_dd) if max_dd != 0 else 0.0
    ann_vol = compute_annualised_vol(port_returns)
    total_ret = float((1 + port_returns).prod() - 1)

    bench_cagr = compute_cagr(bench_returns) if len(bench_returns) > 0 else None
    bench_sharpe = compute_sharpe(bench_returns) if len(bench_returns) > 0 else None
    bench_max_dd = compute_max_drawdown(bench_returns) if len(bench_returns) > 0 else None
    bench_ann_vol = compute_annualised_vol(bench_returns) if len(bench_returns) > 0 else None
    bench_total_ret = float((1 + bench_returns).prod() - 1) if len(bench_returns) > 0 else None

    final_value = float(port_growth.iloc[-1]) if len(port_growth) > 0 else args.initial_value
    bench_final = float(bench_growth.iloc[-1]) if len(bench_growth) > 0 else None

    actual_start = str(port_returns.index[0].date()) if len(port_returns) > 0 else args.start
    actual_end = str(port_returns.index[-1].date()) if len(port_returns) > 0 else args.end

    output = {
        "growth_series": series_to_dict(port_growth),
        "benchmark_growth_series": series_to_dict(bench_growth) if len(bench_growth) > 0 else {},
        "cagr": round(cagr, 6),
        "sharpe": round(sharpe, 6),
        "sortino": round(min(sortino, 99.9999), 6),
        "max_drawdown": round(max_dd, 6),
        "calmar_ratio": round(calmar, 6),
        "annualised_volatility": round(ann_vol, 6),
        "total_return": round(total_ret, 6),
        "benchmark_cagr": round(bench_cagr, 6) if bench_cagr is not None else None,
        "benchmark_sharpe": round(bench_sharpe, 6) if bench_sharpe is not None else None,
        "benchmark_max_drawdown": round(bench_max_dd, 6) if bench_max_dd is not None else None,
        "benchmark_annualised_volatility": round(bench_ann_vol, 6) if bench_ann_vol is not None else None,
        "benchmark_total_return": round(bench_total_ret, 6) if bench_total_ret is not None else None,
        "monthly_returns": monthly_returns_table(port_returns, bench_returns) if len(bench_returns) > 0 else [],
        "tickers_used": tickers_final,
        "weights_used": [round(w, 6) for w in weights_final],
        "tickers_dropped": tickers_dropped,
        "start_date": actual_start,
        "end_date": actual_end,
        "rebalance_frequency": args.rebalance,
        "benchmark": benchmark,
        "initial_value": args.initial_value,
        "final_value": round(final_value, 4),
        "benchmark_final_value": round(bench_final, 4) if bench_final is not None else None,
    }

    print(json.dumps(output, default=str))


if __name__ == "__main__":
    main()
