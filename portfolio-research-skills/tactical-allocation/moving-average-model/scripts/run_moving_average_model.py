#!/usr/bin/env python3
"""
Moving Average Model — tactical-allocation skill
Backtests a moving-average tactical overlay strategy.
Prints a single JSON object to stdout.

Usage:
    python run_moving_average_model.py \
        --tickers SPY,AGG \
        --weights 0.6,0.4 \
        --start-date 2018-01-01 \
        --end-date 2023-12-31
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

    return prices.dropna(how="all").ffill()


def build_blended_price(prices, tickers, weights):
    """
    Construct blended portfolio price: normalise each ticker to 1.0 at first date,
    then take weighted sum.
    """
    blended = pd.Series(0.0, index=prices.index)
    for ticker, weight in zip(tickers, weights):
        if ticker not in prices.columns:
            _fail(f"Ticker '{ticker}' not found in downloaded price data.")
        normalised = prices[ticker] / prices[ticker].iloc[0]
        blended += weight * normalised
    return blended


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


def run_ma_model(params):
    tickers = params.get("tickers")
    weights_raw = params.get("weights")
    short_ma = int(params.get("short_ma", 50))
    long_ma = int(params.get("long_ma", 200))
    signal_type = str(params.get("signal_type", "crossover")).lower()
    safe_haven_ticker = str(params.get("safe_haven_ticker", "SHY"))
    start_date = params.get("start_date")
    end_date = params.get("end_date")
    transaction_cost = float(params.get("transaction_cost", 0))
    risk_free_rate = float(params.get("risk_free_rate", 0))

    # Validate
    if not tickers or not weights_raw:
        _fail("tickers and weights are required.")
    weights = [float(w) for w in weights_raw]
    if abs(sum(weights) - 1.0) > 0.001:
        _fail(f"weights must sum to 1.0 (got {sum(weights):.4f}).")
    if short_ma < 2:
        _fail("short_ma must be >= 2.")
    if long_ma <= short_ma:
        _fail("long_ma must be > short_ma.")
    if signal_type not in ("crossover", "price_above_ma"):
        _fail("signal_type must be 'crossover' or 'price_above_ma'.")
    if not start_date:
        _fail("start_date is required.")
    if end_date is None:
        end_date = datetime.today().strftime("%Y-%m-%d")

    # Fetch prices — need extra history for MA warm-up
    warmup_start = (
        pd.Timestamp(start_date) - pd.DateOffset(days=long_ma * 2)
    ).strftime("%Y-%m-%d")

    use_cash_as_haven = safe_haven_ticker.upper() == "CASH"
    all_tickers = list(tickers) + ([safe_haven_ticker] if not use_cash_as_haven else [])
    prices = fetch_prices(all_tickers, warmup_start, end_date)

    if prices.empty:
        _fail("No price data returned. Check tickers and date range.")

    # Check all portfolio tickers present
    for t in tickers:
        if t not in prices.columns:
            _fail(f"No price data found for ticker '{t}'.")

    # Build blended portfolio price using full history (for MA warm-up)
    portfolio_prices = prices[[t for t in tickers if t in prices.columns]]
    portfolio_prices = portfolio_prices.dropna(how="all").ffill()

    blended = build_blended_price(portfolio_prices, tickers, weights)

    # Compute MAs
    short_ma_series = blended.rolling(window=short_ma, min_periods=short_ma).mean()
    long_ma_series = blended.rolling(window=long_ma, min_periods=long_ma).mean()

    # Generate signals (starting from first valid long_ma date)
    first_valid = long_ma_series.first_valid_index()
    if first_valid is None:
        _fail(f"Not enough data to compute {long_ma}-day moving average. Extend start_date.")

    # Clip to backtest window
    bt_start = pd.Timestamp(start_date)
    # Use first_valid or bt_start, whichever is later
    effective_start = max(first_valid, bt_start)

    blended_bt = blended[blended.index >= effective_start]
    short_ma_bt = short_ma_series[short_ma_series.index >= effective_start]
    long_ma_bt = long_ma_series[long_ma_series.index >= effective_start]

    if blended_bt.empty:
        _fail("Backtest window is too short for the specified moving average parameters.")

    # Build signal series
    if signal_type == "crossover":
        signal_series = (short_ma_bt > long_ma_bt).map({True: "bull", False: "bear"})
    else:  # price_above_ma
        signal_series = (blended_bt > long_ma_bt).map({True: "bull", False: "bear"})

    # Safe haven returns
    if use_cash_as_haven:
        safe_haven_returns = pd.Series(0.0, index=blended_bt.index)
    else:
        if safe_haven_ticker not in prices.columns:
            _fail(f"Safe haven ticker '{safe_haven_ticker}' not found. Try 'SHY', 'BIL', or 'CASH'.")
        sh_prices = prices[safe_haven_ticker][prices.index >= effective_start].ffill()
        safe_haven_returns = sh_prices.pct_change().fillna(0)

    # Portfolio daily returns
    port_daily_ret = blended_bt.pct_change().fillna(0)

    # Tactical strategy: bull → portfolio, bear → safe haven
    prev_signal = signal_series.iloc[0]
    tactical_values = [100.0]
    buyhold_values = [100.0]

    signal_history = {}
    num_transitions = 0

    for i, (date, sig) in enumerate(signal_series.items()):
        if i == 0:
            signal_history[date.strftime("%Y-%m-%d")] = {
                "signal": sig,
                "short_ma_value": round(float(short_ma_bt.get(date, float("nan"))), 6),
                "long_ma_value": round(float(long_ma_bt.get(date, float("nan"))), 6),
                "portfolio_price": round(float(blended_bt.get(date, float("nan"))), 6),
            }
            continue

        # Count transitions
        if sig != prev_signal:
            num_transitions += 1
            # Apply transaction cost on transition
            if transaction_cost > 0:
                tactical_values[-1] *= (1 - transaction_cost)

        # Daily return for tactical strategy
        if sig == "bull":
            day_ret = float(port_daily_ret.get(date, 0))
        else:
            day_ret = float(safe_haven_returns.get(date, 0))

        tactical_values.append(tactical_values[-1] * (1 + day_ret))
        buyhold_values.append(buyhold_values[-1] * (1 + float(port_daily_ret.get(date, 0))))

        signal_history[date.strftime("%Y-%m-%d")] = {
            "signal": sig,
            "short_ma_value": round(float(short_ma_bt.get(date, float("nan"))), 6),
            "long_ma_value": round(float(long_ma_bt.get(date, float("nan"))), 6),
            "portfolio_price": round(float(blended_bt.get(date, float("nan"))), 6),
        }
        prev_signal = sig

    dates = [d.strftime("%Y-%m-%d") for d in signal_series.index]

    tactical_series = pd.Series(tactical_values, index=signal_series.index)
    buyhold_series = pd.Series(buyhold_values, index=signal_series.index)

    tactical_cagr, tactical_sharpe, tactical_max_dd = compute_stats(tactical_series, risk_free_rate)
    buyhold_cagr, buyhold_sharpe, buyhold_max_dd = compute_stats(buyhold_series, risk_free_rate)

    time_in_market = float((signal_series == "bull").mean())

    tactical_return_dict = {d: round(v, 4) for d, v in zip(dates, tactical_values)}
    buyhold_return_dict = {d: round(v, 4) for d, v in zip(dates, buyhold_values)}

    result = {
        "signal_history": signal_history,
        "tactical_return_series": tactical_return_dict,
        "buyhold_return_series": buyhold_return_dict,
        "time_in_market_pct": round(time_in_market, 4),
        "num_signals": num_transitions,
        "tactical_cagr": round(tactical_cagr, 6),
        "buyhold_cagr": round(buyhold_cagr, 6),
        "tactical_sharpe": round(tactical_sharpe, 4),
        "buyhold_sharpe": round(buyhold_sharpe, 4),
        "tactical_max_drawdown": round(tactical_max_dd, 4),
        "buyhold_max_drawdown": round(buyhold_max_dd, 4),
        "safe_haven_ticker_used": safe_haven_ticker,
        "backtest_summary": {
            "start_date": effective_start.strftime("%Y-%m-%d"),
            "end_date": end_date,
            "short_ma": short_ma,
            "long_ma": long_ma,
            "signal_type": signal_type,
            "num_trading_days": len(dates),
        },
    }
    return result


def main():
    parser = argparse.ArgumentParser(description="Moving average tactical overlay model backtest.")
    parser.add_argument("--tickers", required=True, help="Comma-separated tickers, e.g. SPY,AGG")
    parser.add_argument("--weights", required=True, help="Comma-separated weights, e.g. 0.6,0.4")
    parser.add_argument("--short-ma", type=int, default=50, help="Short moving average window in days (default 50)")
    parser.add_argument("--long-ma", type=int, default=200, help="Long moving average window in days (default 200)")
    parser.add_argument("--signal-type", default="crossover", choices=["crossover", "price_above_ma"],
                        help="Signal generation method (default crossover)")
    parser.add_argument("--safe-haven-ticker", default="SHY", help="Safe haven ticker when in bear regime (default SHY)")
    parser.add_argument("--start-date", required=True, help="Backtest start date YYYY-MM-DD")
    parser.add_argument("--end-date", required=True, help="Backtest end date YYYY-MM-DD")
    args = parser.parse_args()

    tickers = [t.strip().upper() for t in args.tickers.split(",")]
    weights_raw = [float(w.strip()) for w in args.weights.split(",")]

    params = {
        "tickers": tickers,
        "weights": weights_raw,
        "short_ma": args.short_ma,
        "long_ma": args.long_ma,
        "signal_type": args.signal_type,
        "safe_haven_ticker": args.safe_haven_ticker,
        "start_date": args.start_date,
        "end_date": args.end_date,
    }

    try:
        result = run_ma_model(params)
        print(json.dumps(result, indent=2))
    except SystemExit:
        raise
    except Exception as e:
        _fail(str(e), traceback.format_exc())


if __name__ == "__main__":
    main()
