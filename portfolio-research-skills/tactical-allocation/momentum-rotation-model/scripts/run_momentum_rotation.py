#!/usr/bin/env python3
"""
Momentum Rotation Model — tactical-allocation skill
Backtests a momentum-based rotation strategy over a universe of tickers.
Prints a single JSON object to stdout.

Usage:
    python run_momentum_rotation.py \
        --tickers SPY,QQQ,EFA,EEM,AGG \
        --start-date 2018-01-01 \
        --end-date 2023-12-31 \
        --top-n 3
"""

import argparse
import json
import sys
import traceback
from datetime import datetime, timedelta

import numpy as np
import pandas as pd


def _fail(msg, tb=None):
    out = {"error": msg}
    if tb:
        out["traceback"] = tb
    print(json.dumps(out))
    sys.exit(1)


def fetch_prices(tickers, start_date, end_date):
    """Fetch adjusted close prices via yfinance."""
    try:
        import yfinance as yf
    except ImportError:
        _fail("yfinance is not installed. Run: pip install yfinance")

    data = yf.download(tickers, start=start_date, end=end_date, auto_adjust=True, progress=False)

    if len(tickers) == 1:
        prices = data[["Close"]].copy()
        prices.columns = tickers
    else:
        prices = data["Close"].copy()

    prices = prices.dropna(how="all")
    return prices


def get_rebalance_dates(prices, rebalance_frequency, start_date, lookback_months, skip_months):
    """Generate rebalance dates after the warm-up period."""
    # Warm-up: need lookback_months + skip_months of data
    warmup_months = lookback_months + skip_months
    warmup_start = pd.Timestamp(start_date) + pd.DateOffset(months=warmup_months)

    if rebalance_frequency == "monthly":
        freq = "MS"  # month start
    elif rebalance_frequency == "quarterly":
        freq = "QS"
    else:
        _fail(f"rebalance_frequency must be 'monthly' or 'quarterly'. Got: '{rebalance_frequency}'")

    rebal_dates = pd.date_range(start=warmup_start, end=prices.index[-1], freq=freq)
    # Map to nearest available trading date
    valid_dates = []
    for d in rebal_dates:
        idx = prices.index.searchsorted(d)
        if idx < len(prices.index):
            valid_dates.append(prices.index[idx])
    return valid_dates


def compute_momentum_score(prices, rebal_date, lookback_months, skip_months):
    """
    Compute momentum score for each asset at rebal_date.
    Score = return from (rebal_date - lookback_months - skip_months) to (rebal_date - skip_months).
    """
    end_date = rebal_date - pd.DateOffset(months=skip_months)
    start_date = end_date - pd.DateOffset(months=lookback_months)

    # Find nearest available dates
    end_idx = prices.index.searchsorted(end_date, side="right") - 1
    start_idx = prices.index.searchsorted(start_date, side="right") - 1

    if start_idx < 0 or end_idx < 0 or start_idx >= end_idx:
        return {}

    scores = {}
    for ticker in prices.columns:
        p_start = prices[ticker].iloc[start_idx]
        p_end = prices[ticker].iloc[end_idx]
        if pd.notna(p_start) and pd.notna(p_end) and p_start > 0:
            scores[ticker] = float((p_end / p_start) - 1)
    return scores


def run_backtest(params):
    universe_tickers = params.get("universe_tickers")
    lookback_months = int(params.get("lookback_months", 12))
    skip_months = int(params.get("skip_months", 1))
    top_n = int(params.get("top_n"))
    rebalance_frequency = str(params.get("rebalance_frequency", "monthly")).lower()
    start_date = params.get("start_date")
    end_date = params.get("end_date")
    initial_value = float(params.get("initial_value", 10000))
    transaction_cost = float(params.get("transaction_cost", 0))
    risk_free_rate = float(params.get("risk_free_rate", 0))

    # Validate
    if not universe_tickers or len(universe_tickers) < 2:
        _fail("universe_tickers must contain at least 2 tickers.")
    universe_tickers = list(dict.fromkeys(universe_tickers))  # dedup preserving order
    if top_n < 1 or top_n >= len(universe_tickers):
        _fail(f"top_n must be >= 1 and < len(universe_tickers) ({len(universe_tickers)}). Got {top_n}.")
    if lookback_months < 1 or lookback_months > 60:
        _fail("lookback_months must be between 1 and 60.")
    if skip_months < 0 or skip_months >= lookback_months:
        _fail("skip_months must be >= 0 and < lookback_months.")
    if not start_date:
        _fail("start_date is required.")
    if end_date is None:
        end_date = datetime.today().strftime("%Y-%m-%d")

    # Fetch prices — need extra history for warm-up
    warmup_start = (
        pd.Timestamp(start_date) - pd.DateOffset(months=lookback_months + skip_months + 2)
    ).strftime("%Y-%m-%d")

    prices = fetch_prices(universe_tickers, warmup_start, end_date)
    if prices.empty:
        _fail("No price data returned. Check tickers and date range.")

    # Fill forward any missing prices
    prices = prices.ffill()

    # Get rebalance dates
    rebal_dates = get_rebalance_dates(prices, rebalance_frequency, start_date, lookback_months, skip_months)
    if len(rebal_dates) == 0:
        _fail("No rebalance dates generated. Check start_date, end_date, and lookback parameters.")

    # --- Backtest ---
    # Clip prices to backtest window
    backtest_prices = prices[prices.index >= pd.Timestamp(start_date)]
    if backtest_prices.empty:
        _fail("No price data in backtest window. Check start_date.")

    # Daily returns
    daily_returns = backtest_prices.pct_change().fillna(0)

    # Strategy portfolio
    portfolio_value = initial_value
    portfolio_values = {backtest_prices.index[0].strftime("%Y-%m-%d"): initial_value}

    # Current holdings (ticker -> weight)
    current_holdings = {}
    holdings_history = {}
    momentum_scores_history = {}
    ticker_hold_counts = {t: 0 for t in universe_tickers}

    # Equal-weight benchmark
    ew_weight = 1.0 / len(universe_tickers)
    ew_value = initial_value
    ew_values = {backtest_prices.index[0].strftime("%Y-%m-%d"): initial_value}

    rebal_set = set(d.date() for d in rebal_dates)
    prev_holdings = set()

    for i, date in enumerate(backtest_prices.index[1:], start=1):
        day_ret = daily_returns.iloc[i]

        # Apply daily return to strategy portfolio
        if current_holdings:
            port_ret = sum(w * day_ret.get(t, 0) for t, w in current_holdings.items())
        else:
            port_ret = 0.0
        portfolio_value *= (1 + port_ret)

        # Apply daily return to equal-weight benchmark
        ew_ret = sum(ew_weight * day_ret.get(t, 0) for t in universe_tickers if t in day_ret)
        ew_value *= (1 + ew_ret)

        date_str = date.strftime("%Y-%m-%d")
        portfolio_values[date_str] = round(portfolio_value, 4)
        ew_values[date_str] = round(ew_value, 4)

        # Rebalance if this is a rebalance date
        if date.date() in rebal_set:
            scores = compute_momentum_score(prices, date, lookback_months, skip_months)
            if len(scores) < top_n:
                continue  # not enough data yet

            # Rank by score descending
            ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            selected = [t for t, _ in ranked[:top_n]]
            new_weight = 1.0 / top_n

            # Compute turnover
            new_holdings_set = set(selected)
            if prev_holdings:
                changed = len(new_holdings_set.symmetric_difference(prev_holdings))
                turnover = changed / (2 * top_n)
            else:
                turnover = 1.0

            # Apply transaction cost
            if transaction_cost > 0:
                portfolio_value *= (1 - transaction_cost * turnover * 2)

            current_holdings = {t: new_weight for t in selected}
            holdings_history[date_str] = selected
            momentum_scores_history[date_str] = {t: round(s, 6) for t, s in scores.items()}

            for t in selected:
                ticker_hold_counts[t] = ticker_hold_counts.get(t, 0) + 1

            prev_holdings = new_holdings_set

    # --- Statistics ---
    values_series = pd.Series(portfolio_values)
    values_series.index = pd.to_datetime(values_series.index)
    values_series = values_series.sort_index()

    ew_series = pd.Series(ew_values)
    ew_series.index = pd.to_datetime(ew_series.index)
    ew_series = ew_series.sort_index()

    def compute_stats(series, rf=0.0):
        daily_ret = series.pct_change().dropna()
        n_days = len(daily_ret)
        if n_days < 2:
            return 0.0, 0.0, 0.0
        total_return = series.iloc[-1] / series.iloc[0] - 1
        n_years = n_days / 252
        cagr = (1 + total_return) ** (1 / n_years) - 1 if n_years > 0 else 0.0
        ann_vol = daily_ret.std() * np.sqrt(252)
        sharpe = (cagr - rf) / ann_vol if ann_vol > 0 else 0.0
        # Max drawdown
        roll_max = series.cummax()
        drawdown = (series - roll_max) / roll_max
        max_dd = float(drawdown.min())
        return float(cagr), float(sharpe), max_dd

    cagr, sharpe, max_dd = compute_stats(values_series, risk_free_rate)
    ew_cagr, ew_sharpe, ew_max_dd = compute_stats(ew_series, risk_free_rate)

    # Average turnover
    if len(holdings_history) > 1:
        rebal_dates_sorted = sorted(holdings_history.keys())
        turnovers = []
        prev_set = set()
        for d in rebal_dates_sorted:
            curr_set = set(holdings_history[d])
            if prev_set:
                changed = len(curr_set.symmetric_difference(prev_set))
                turnovers.append(changed / (2 * top_n))
            prev_set = curr_set
        avg_turnover = float(np.mean(turnovers)) if turnovers else 0.0
    else:
        avg_turnover = 0.0

    result = {
        "portfolio_return_series": portfolio_values,
        "equal_weight_return_series": ew_values,
        "holdings_history": holdings_history,
        "momentum_scores_history": momentum_scores_history,
        "cagr": round(cagr, 6),
        "sharpe": round(sharpe, 4),
        "max_drawdown": round(max_dd, 4),
        "avg_monthly_turnover": round(avg_turnover, 4),
        "equal_weight_cagr": round(ew_cagr, 6),
        "equal_weight_sharpe": round(ew_sharpe, 4),
        "equal_weight_max_drawdown": round(ew_max_dd, 4),
        "ticker_hold_counts": ticker_hold_counts,
        "backtest_summary": {
            "start_date": start_date,
            "end_date": end_date,
            "num_rebalances": len(holdings_history),
            "num_tickers": len(universe_tickers),
            "top_n": top_n,
            "lookback_months": lookback_months,
            "skip_months": skip_months,
            "rebalance_frequency": rebalance_frequency,
        },
    }
    return result


def main():
    parser = argparse.ArgumentParser(description="Momentum rotation model backtest.")
    parser.add_argument("--tickers", required=True, help="Comma-separated universe tickers, e.g. SPY,QQQ,EFA,EEM,AGG")
    parser.add_argument("--lookback-months", type=int, default=12, help="Momentum lookback period in months (default 12)")
    parser.add_argument("--skip-months", type=int, default=1, help="Skip months to avoid short-term reversal (default 1)")
    parser.add_argument("--top-n", type=int, default=3, help="Number of top momentum assets to hold (default 3)")
    parser.add_argument("--rebalance-frequency", default="monthly", choices=["monthly", "quarterly"],
                        help="Rebalance frequency (default monthly)")
    parser.add_argument("--start-date", required=True, help="Backtest start date YYYY-MM-DD")
    parser.add_argument("--end-date", required=True, help="Backtest end date YYYY-MM-DD")
    parser.add_argument("--initial-value", type=float, default=10000.0, help="Initial portfolio value (default 10000)")
    args = parser.parse_args()

    universe_tickers = [t.strip().upper() for t in args.tickers.split(",")]

    params = {
        "universe_tickers": universe_tickers,
        "lookback_months": args.lookback_months,
        "skip_months": args.skip_months,
        "top_n": args.top_n,
        "rebalance_frequency": args.rebalance_frequency,
        "start_date": args.start_date,
        "end_date": args.end_date,
        "initial_value": args.initial_value,
    }

    try:
        result = run_backtest(params)
        print(json.dumps(result, indent=2))
    except SystemExit:
        raise
    except Exception as e:
        _fail(str(e), traceback.format_exc())


if __name__ == "__main__":
    main()
