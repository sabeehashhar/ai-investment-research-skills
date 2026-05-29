#!/usr/bin/env python3
"""
Volatility Targeting Model — tactical-allocation skill
Backtests a vol-scaling overlay that adjusts portfolio exposure based on realised volatility.
Optionally applies a Morningstar star rating valuation scalar.
Prints a single JSON object to stdout.

Usage:
    python run_volatility_targeting.py \
        --tickers SPY,AGG \
        --weights 0.6,0.4 \
        --start-date 2018-01-01 \
        --end-date 2023-12-31 \
        --target-volatility 0.10
"""

import argparse
import json
import sys
import traceback
from datetime import datetime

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

    return prices.dropna(how="all").ffill()


def compute_stats(values_series, risk_free_rate=0.0):
    """Compute CAGR, Sharpe, max drawdown from a cumulative value series."""
    daily_ret = values_series.pct_change().dropna()
    n_days = len(daily_ret)
    if n_days < 2:
        return 0.0, 0.0, 0.0
    total_return = values_series.iloc[-1] / values_series.iloc[0] - 1
    n_years = n_days / 252
    cagr = (1 + total_return) ** (1 / n_years) - 1 if n_years > 0 else 0.0
    ann_vol = daily_ret.std() * np.sqrt(252)
    sharpe = (cagr - risk_free_rate) / ann_vol if ann_vol > 0 else 0.0
    roll_max = values_series.cummax()
    drawdown = (values_series - roll_max) / roll_max
    max_dd = float(drawdown.min())
    return float(cagr), float(sharpe), max_dd


def apply_morningstar_scalar(target_vol, star_rating):
    """
    Apply Morningstar valuation-aware vol scalar based on weighted-avg star rating.
    < 2: reduce by 20%; > 4: increase by 10%; 2-4: no adjustment.
    Returns (effective_target_vol, scalar_applied).
    """
    if star_rating < 2.0:
        scalar = 0.80
    elif star_rating > 4.0:
        scalar = 1.10
    else:
        scalar = 1.0
    return target_vol * scalar, scalar


def get_rebalance_mask(index, rebalance_frequency):
    """Return a boolean mask indicating which dates are rebalance dates."""
    if rebalance_frequency == "daily":
        return pd.Series(True, index=index)
    elif rebalance_frequency == "weekly":
        # Rebalance on Mondays (or first available day each week)
        return pd.Series(index.to_series().dt.dayofweek == 0, index=index)
    elif rebalance_frequency == "monthly":
        # Rebalance on first trading day of each month
        month_starts = index.to_series().dt.month != index.to_series().dt.month.shift(1)
        return pd.Series(month_starts.values, index=index)
    else:
        _fail(f"rebalance_frequency must be 'daily', 'weekly', or 'monthly'. Got: '{rebalance_frequency}'")


def run_vol_targeting(params):
    tickers = params.get("tickers")
    weights_raw = params.get("weights")
    target_volatility = float(params.get("target_volatility", 0.10))
    lookback_vol_window = int(params.get("lookback_vol_window", 21))
    max_leverage = float(params.get("max_leverage", 1.0))
    rebalance_frequency = str(params.get("rebalance_frequency", "daily")).lower()
    safe_haven_ticker = str(params.get("safe_haven_ticker", "SHY"))
    start_date = params.get("start_date")
    end_date = params.get("end_date")
    star_override = params.get("morningstar_star_override")

    # Validate
    if not tickers or not weights_raw:
        _fail("tickers and weights are required.")
    weights = [float(w) for w in weights_raw]
    if abs(sum(weights) - 1.0) > 0.001:
        _fail(f"weights must sum to 1.0 (got {sum(weights):.4f}).")
    if target_volatility <= 0 or target_volatility >= 2:
        _fail("target_volatility must be > 0 and < 2.")
    if lookback_vol_window < 5:
        _fail("lookback_vol_window must be >= 5.")
    if max_leverage <= 0:
        _fail("max_leverage must be > 0.")
    if rebalance_frequency not in ("daily", "weekly", "monthly"):
        _fail("rebalance_frequency must be 'daily', 'weekly', or 'monthly'.")
    if not start_date:
        _fail("start_date is required.")
    if end_date is None:
        end_date = datetime.today().strftime("%Y-%m-%d")

    # Validate star override
    if star_override is not None:
        star_override = float(star_override)
        if star_override < 1.0 or star_override > 5.0:
            _fail("morningstar_star_override must be between 1.0 and 5.0.")

    # Apply Morningstar scalar
    if star_override is not None:
        effective_target_vol, ms_scalar = apply_morningstar_scalar(target_volatility, star_override)
    else:
        effective_target_vol = target_volatility
        ms_scalar = None

    # Fetch prices — need lookback_vol_window extra history
    warmup_start = (
        pd.Timestamp(start_date) - pd.DateOffset(days=lookback_vol_window * 3)
    ).strftime("%Y-%m-%d")

    use_cash = safe_haven_ticker.upper() == "CASH"
    all_tickers = list(tickers) + ([safe_haven_ticker] if not use_cash else [])
    prices = fetch_prices(all_tickers, warmup_start, end_date)

    if prices.empty:
        _fail("No price data returned. Check tickers and date range.")

    for t in tickers:
        if t not in prices.columns:
            _fail(f"No price data found for ticker '{t}'.")

    # Build blended portfolio daily returns
    port_prices = prices[[t for t in tickers if t in prices.columns]].dropna(how="all").ffill()
    port_daily_ret = pd.DataFrame({t: port_prices[t].pct_change() for t in tickers}).fillna(0)
    portfolio_daily_ret = (port_daily_ret * weights).sum(axis=1)

    # Safe haven daily returns
    if use_cash:
        safe_haven_ret = pd.Series(0.0, index=portfolio_daily_ret.index)
    else:
        if safe_haven_ticker not in prices.columns:
            _fail(f"Safe haven ticker '{safe_haven_ticker}' not found.")
        sh_prices = prices[safe_haven_ticker].ffill()
        safe_haven_ret = sh_prices.pct_change().fillna(0)

    # Realised volatility (rolling std of daily returns * sqrt(252))
    realised_vol = portfolio_daily_ret.rolling(window=lookback_vol_window, min_periods=lookback_vol_window).std() * np.sqrt(252)

    # Clip to backtest window
    bt_start = pd.Timestamp(start_date)
    portfolio_daily_ret_bt = portfolio_daily_ret[portfolio_daily_ret.index >= bt_start]
    realised_vol_bt = realised_vol[realised_vol.index >= bt_start].dropna()
    safe_haven_ret_bt = safe_haven_ret[safe_haven_ret.index >= bt_start]

    if realised_vol_bt.empty:
        _fail("Insufficient data to compute realised volatility. Extend start_date or reduce lookback_vol_window.")

    effective_start = realised_vol_bt.index[0]
    portfolio_daily_ret_bt = portfolio_daily_ret_bt[portfolio_daily_ret_bt.index >= effective_start]
    safe_haven_ret_bt = safe_haven_ret_bt[safe_haven_ret_bt.index >= effective_start]

    # Rebalance mask
    rebal_mask = get_rebalance_mask(portfolio_daily_ret_bt.index, rebalance_frequency)

    # Backtest loop
    targeted_values = [100.0]
    constant_values = [100.0]
    leverage_history = {}
    realised_vol_out = {}

    current_scale = 1.0  # Initial scale

    for i, date in enumerate(portfolio_daily_ret_bt.index):
        if i == 0:
            # Record initial state
            rv = float(realised_vol_bt.get(date, effective_target_vol))
            scale = min(effective_target_vol / rv if rv > 0 else max_leverage, max_leverage)
            current_scale = scale
            leverage_history[date.strftime("%Y-%m-%d")] = round(current_scale, 6)
            realised_vol_out[date.strftime("%Y-%m-%d")] = round(rv, 6)
            continue

        # On rebalance dates, update position scale
        if rebal_mask.get(date, False):
            rv = float(realised_vol_bt.get(date, np.nan))
            if not np.isnan(rv) and rv > 0:
                current_scale = min(effective_target_vol / rv, max_leverage)
            leverage_history[date.strftime("%Y-%m-%d")] = round(current_scale, 6)
            realised_vol_out[date.strftime("%Y-%m-%d")] = round(rv, 6)

        # Daily returns
        port_ret = float(portfolio_daily_ret_bt.get(date, 0))
        sh_ret = float(safe_haven_ret_bt.get(date, 0))

        # Vol-targeted return: scale * portfolio + (1 - scale) * safe_haven
        targeted_daily = current_scale * port_ret + (1 - current_scale) * sh_ret
        # Constant-weight return: always 100% portfolio
        constant_daily = port_ret

        targeted_values.append(targeted_values[-1] * (1 + targeted_daily))
        constant_values.append(constant_values[-1] * (1 + constant_daily))

    dates = [d.strftime("%Y-%m-%d") for d in portfolio_daily_ret_bt.index]

    targeted_series = pd.Series(targeted_values, index=portfolio_daily_ret_bt.index)
    constant_series = pd.Series(constant_values, index=portfolio_daily_ret_bt.index)

    targeted_cagr, targeted_sharpe, targeted_max_dd = compute_stats(targeted_series)
    constant_cagr, constant_sharpe, constant_max_dd = compute_stats(constant_series)

    # Leverage statistics
    lev_values = list(leverage_history.values())
    avg_leverage = float(np.mean(lev_values)) if lev_values else 0.0
    pct_at_max = float(np.mean([abs(v - max_leverage) < 0.001 for v in lev_values])) if lev_values else 0.0

    targeted_return_dict = {d: round(v, 4) for d, v in zip(dates, targeted_values)}
    constant_return_dict = {d: round(v, 4) for d, v in zip(dates, constant_values)}

    result = {
        "leverage_history": leverage_history,
        "realised_vol_series": realised_vol_out,
        "targeted_return_series": targeted_return_dict,
        "constant_weight_return_series": constant_return_dict,
        "avg_leverage": round(avg_leverage, 4),
        "pct_time_at_max_leverage": round(pct_at_max, 4),
        "targeted_cagr": round(targeted_cagr, 6),
        "targeted_max_drawdown": round(targeted_max_dd, 4),
        "targeted_sharpe": round(targeted_sharpe, 4),
        "constant_weight_cagr": round(constant_cagr, 6),
        "constant_weight_max_drawdown": round(constant_max_dd, 4),
        "constant_weight_sharpe": round(constant_sharpe, 4),
        "effective_target_vol": round(effective_target_vol, 6),
        "morningstar_scalar_applied": round(ms_scalar, 4) if ms_scalar is not None else None,
        "backtest_summary": {
            "start_date": effective_start.strftime("%Y-%m-%d"),
            "end_date": end_date,
            "target_volatility": target_volatility,
            "effective_target_vol": round(effective_target_vol, 6),
            "lookback_vol_window": lookback_vol_window,
            "max_leverage": max_leverage,
            "rebalance_frequency": rebalance_frequency,
            "num_trading_days": len(dates),
        },
    }
    return result


def main():
    parser = argparse.ArgumentParser(description="Volatility targeting tactical overlay model backtest.")
    parser.add_argument("--tickers", required=True, help="Comma-separated tickers, e.g. SPY,AGG")
    parser.add_argument("--weights", required=True, help="Comma-separated weights, e.g. 0.6,0.4")
    parser.add_argument("--target-volatility", type=float, default=0.10, help="Target annualised volatility (default 0.10)")
    parser.add_argument("--lookback-vol-window", type=int, default=21, help="Lookback window for realised vol in days (default 21)")
    parser.add_argument("--max-leverage", type=float, default=1.0, help="Maximum leverage cap (default 1.0)")
    parser.add_argument("--rebalance-frequency", default="daily", choices=["daily", "weekly", "monthly"],
                        help="Rebalance frequency (default daily)")
    parser.add_argument("--safe-haven-ticker", default="SHY", help="Safe haven ticker when underweight portfolio (default SHY)")
    parser.add_argument("--start-date", required=True, help="Backtest start date YYYY-MM-DD")
    parser.add_argument("--end-date", required=True, help="Backtest end date YYYY-MM-DD")
    parser.add_argument("--star-rating-override", type=float, default=None,
                        help="Weighted avg Morningstar star rating (1-5) for valuation scalar")
    args = parser.parse_args()

    tickers = [t.strip().upper() for t in args.tickers.split(",")]
    weights_raw = [float(w.strip()) for w in args.weights.split(",")]

    params = {
        "tickers": tickers,
        "weights": weights_raw,
        "target_volatility": args.target_volatility,
        "lookback_vol_window": args.lookback_vol_window,
        "max_leverage": args.max_leverage,
        "rebalance_frequency": args.rebalance_frequency,
        "safe_haven_ticker": args.safe_haven_ticker,
        "start_date": args.start_date,
        "end_date": args.end_date,
        "morningstar_star_override": args.star_rating_override,
    }

    try:
        result = run_vol_targeting(params)
        print(json.dumps(result, indent=2))
    except SystemExit:
        raise
    except Exception as e:
        _fail(str(e), traceback.format_exc())


if __name__ == "__main__":
    main()
