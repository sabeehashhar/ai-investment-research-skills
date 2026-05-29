#!/usr/bin/env python3
"""
run_portfolio_performance_attribution.py

Brinson-Hood-Beebower performance attribution at the security level.
Prints a single JSON object to stdout. Errors go to stderr.

Usage:
    python run_portfolio_performance_attribution.py \
        --tickers AAPL,MSFT,BND \
        --weights 0.4,0.4,0.2 \
        --benchmark-tickers AAPL,MSFT,BND,GLD \
        --benchmark-weights 0.35,0.35,0.2,0.1 \
        --start 2022-01-01 \
        --end 2023-12-31

Notes:
    - If --benchmark-tickers / --benchmark-weights are omitted, the script uses
      equal weights across the same tickers as the portfolio.
    - To use a single-ticker benchmark (e.g. SPY), pass it as a single-entry
      --benchmark-tickers/weights pair. The SPY return becomes the benchmark
      total return and each portfolio holding's benchmark weight is its
      portfolio weight (simplified BHB).
"""

import argparse
import json
import sys

import numpy as np
import pandas as pd
import yfinance as yf


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def download_period_returns(tickers: list[str], start: str, end: str) -> dict[str, float]:
    """Compute period total returns for a list of tickers."""
    if not tickers:
        return {}
    raw = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    if isinstance(raw.columns, pd.MultiIndex):
        prices = raw["Close"]
    else:
        prices = raw[["Close"]] if "Close" in raw.columns else raw

    if isinstance(prices, pd.Series):
        prices = prices.to_frame(name=tickers[0])

    prices = prices.ffill().bfill()

    result = {}
    for t in tickers:
        if t in prices.columns:
            col = prices[t].dropna()
            if len(col) >= 2:
                result[t] = float((col.iloc[-1] / col.iloc[0]) - 1)
            else:
                result[t] = None
        else:
            result[t] = None
    return result


def bhb_attribution(
    portfolio_weights: dict[str, float],
    benchmark_weights: dict[str, float],
    portfolio_returns: dict[str, float],
    benchmark_returns: dict[str, float],
    benchmark_total_return: float,
) -> list[dict]:
    """
    Compute BHB attribution for each holding.

    portfolio_weights: {ticker: weight} for portfolio
    benchmark_weights: {ticker: weight} for benchmark
    portfolio_returns: {ticker: return} for portfolio holdings
    benchmark_returns: {ticker: return} used as per-holding benchmark return
    benchmark_total_return: total return of the benchmark (Rb)
    """
    all_tickers = set(list(portfolio_weights.keys()) + list(benchmark_weights.keys()))
    results = []

    for t in all_tickers:
        wp = portfolio_weights.get(t, 0.0)
        wb = benchmark_weights.get(t, 0.0)
        rp = portfolio_returns.get(t, 0.0)
        rb = benchmark_returns.get(t, benchmark_total_return)

        # Replace None returns with 0
        if rp is None:
            rp = 0.0
        if rb is None:
            rb = benchmark_total_return

        active_weight = wp - wb
        allocation_effect = active_weight * (rb - benchmark_total_return)
        selection_effect = wb * (rp - rb)
        interaction_effect = active_weight * (rp - rb)
        total_effect = allocation_effect + selection_effect + interaction_effect

        results.append({
            "ticker": t,
            "portfolio_weight": round(wp, 6),
            "benchmark_weight": round(wb, 6),
            "active_weight": round(active_weight, 6),
            "portfolio_return": round(rp, 6),
            "benchmark_return": round(rb, 6),
            "relative_return": round(rp - rb, 6),
            "allocation_effect": round(allocation_effect, 6),
            "selection_effect": round(selection_effect, 6),
            "interaction_effect": round(interaction_effect, 6),
            "total_effect": round(total_effect, 6),
        })

    results.sort(key=lambda x: x["total_effect"], reverse=True)
    return results


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Brinson-Hood-Beebower performance attribution.")
    parser.add_argument("--tickers", required=True, help="Portfolio tickers, comma-separated")
    parser.add_argument("--weights", required=True, help="Portfolio weights, comma-separated")
    parser.add_argument("--benchmark-tickers", default=None, help="Benchmark tickers, comma-separated")
    parser.add_argument("--benchmark-weights", default=None, help="Benchmark weights, comma-separated")
    parser.add_argument("--start", required=True, help="Start date YYYY-MM-DD")
    parser.add_argument("--end", required=True, help="End date YYYY-MM-DD")
    args = parser.parse_args()

    port_tickers = [t.strip().upper() for t in args.tickers.split(",")]
    port_weights_list = [float(w.strip()) for w in args.weights.split(",")]

    if len(port_tickers) != len(port_weights_list):
        print(json.dumps({"error": "Portfolio tickers and weights must match in length."}), file=sys.stderr)
        sys.exit(1)

    # Normalise portfolio weights
    pw_sum = sum(port_weights_list)
    port_weights_list = [w / pw_sum for w in port_weights_list]
    port_weights = {t: w for t, w in zip(port_tickers, port_weights_list)}

    # Benchmark
    benchmark_used = "equal_weight_fallback"
    if args.benchmark_tickers and args.benchmark_weights:
        bench_tickers = [t.strip().upper() for t in args.benchmark_tickers.split(",")]
        bench_weights_list = [float(w.strip()) for w in args.benchmark_weights.split(",")]
        bw_sum = sum(bench_weights_list)
        bench_weights_list = [w / bw_sum for w in bench_weights_list]
        bench_weights = {t: w for t, w in zip(bench_tickers, bench_weights_list)}

        if len(bench_tickers) == 1:
            benchmark_used = "single_ticker"
        else:
            benchmark_used = "custom"
    else:
        # Equal weight fallback
        bench_tickers = port_tickers
        n = len(bench_tickers)
        bench_weights = {t: 1.0 / n for t in bench_tickers}
        benchmark_used = "equal_weight_fallback"

    # Download returns for all tickers
    all_tickers = list(set(port_tickers + bench_tickers))
    try:
        all_returns = download_period_returns(all_tickers, args.start, args.end)
    except Exception as e:
        print(json.dumps({"error": f"Price download failed: {e}"}), file=sys.stderr)
        sys.exit(1)

    # Identify dropped tickers
    tickers_dropped = [t for t in port_tickers if all_returns.get(t) is None]
    if tickers_dropped:
        print(json.dumps({"warning": f"No return data for: {tickers_dropped}. Using 0 return."}), file=sys.stderr)

    # Portfolio total return
    portfolio_total = sum(
        port_weights.get(t, 0.0) * (all_returns.get(t) or 0.0)
        for t in port_tickers
    )

    # Benchmark total return
    if benchmark_used == "single_ticker":
        single_bench_ticker = bench_tickers[0]
        benchmark_total = all_returns.get(single_bench_ticker) or 0.0
        # Per-holding benchmark return: the individual holding's own return
        # (simplified: each holding's return is its benchmark return,
        #  selection effect measures portfolio vs holding's actual return)
        per_holding_bench_returns = {t: all_returns.get(t) or 0.0 for t in port_tickers}
    else:
        benchmark_total = sum(
            bench_weights.get(t, 0.0) * (all_returns.get(t) or 0.0)
            for t in bench_tickers
        )
        per_holding_bench_returns = {t: all_returns.get(t) or 0.0 for t in all_tickers}

    # Portfolio returns dict
    port_returns_dict = {t: all_returns.get(t) for t in port_tickers}

    # BHB attribution
    attribution = bhb_attribution(
        portfolio_weights=port_weights,
        benchmark_weights=bench_weights,
        portfolio_returns=port_returns_dict,
        benchmark_returns=per_holding_bench_returns,
        benchmark_total_return=benchmark_total,
    )

    # Aggregate effects
    agg_alloc = sum(row["allocation_effect"] for row in attribution)
    agg_select = sum(row["selection_effect"] for row in attribution)
    agg_interact = sum(row["interaction_effect"] for row in attribution)
    total_active = portfolio_total - benchmark_total

    # Top contributors and detractors
    sorted_by_effect = sorted(attribution, key=lambda x: x["total_effect"], reverse=True)
    top_contributors = [
        {"ticker": r["ticker"], "total_effect": r["total_effect"]}
        for r in sorted_by_effect[:3]
        if r["total_effect"] > 0
    ]
    top_detractors = [
        {"ticker": r["ticker"], "total_effect": r["total_effect"]}
        for r in sorted_by_effect[::-1][:3]
        if r["total_effect"] < 0
    ]

    output = {
        "attribution_table": attribution,
        "aggregate_allocation_effect": round(agg_alloc, 6),
        "aggregate_selection_effect": round(agg_select, 6),
        "aggregate_interaction_effect": round(agg_interact, 6),
        "total_active_return": round(total_active, 6),
        "portfolio_total_return": round(portfolio_total, 6),
        "benchmark_total_return": round(benchmark_total, 6),
        "top_contributors": top_contributors,
        "top_detractors": top_detractors,
        "start_date": args.start,
        "end_date": args.end,
        "benchmark_used": benchmark_used,
        "benchmark_tickers": bench_tickers,
        "tickers_dropped": tickers_dropped,
    }

    print(json.dumps(output, default=str))


if __name__ == "__main__":
    main()
