#!/usr/bin/env python3
"""
run_rolling_optimization.py
Walk-forward rolling portfolio optimisation.
Prints a JSON object to stdout.

Usage:
    python run_rolling_optimization.py \
        --tickers "SPY,AGG,GLD,VNQ" \
        --start_date "2015-01-01" \
        --end_date "2024-12-31" \
        --rebalance_frequency "quarterly" \
        --lookback_window 252 \
        --objective "max_sharpe" \
        --min_weight 0.0 \
        --max_weight 1.0 \
        --risk_free_rate 0.045
"""

import argparse
import json
import sys
import warnings
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

try:
    import yfinance as yf
except ImportError:
    print(json.dumps({"error": "yfinance is not installed. Run: pip install yfinance"}))
    sys.exit(1)

try:
    from scipy.optimize import minimize
except ImportError:
    print(json.dumps({"error": "scipy is not installed. Run: pip install scipy"}))
    sys.exit(1)


# ---------------------------------------------------------------------------
# Data fetching
# ---------------------------------------------------------------------------

def fetch_prices(tickers: List[str], start_date: str, end_date: str) -> pd.DataFrame:
    try:
        data = yf.download(tickers, start=start_date, end=end_date, auto_adjust=True, progress=False)
    except Exception as e:
        print(json.dumps({"error": f"Price download failed: {str(e)}"}))
        sys.exit(1)
    if isinstance(data.columns, pd.MultiIndex):
        prices = data["Close"]
    else:
        prices = data[["Close"]] if "Close" in data.columns else data
    return prices.dropna(how="all")


# ---------------------------------------------------------------------------
# Rebalance date generation
# ---------------------------------------------------------------------------

def get_rebalance_dates(
    trading_days: pd.DatetimeIndex,
    frequency: str,
    lookback: int,
) -> List[pd.Timestamp]:
    """Return sorted list of rebalance dates, all after the first lookback_window days."""
    if len(trading_days) <= lookback:
        return []

    eligible = trading_days[lookback:]  # first date we can use

    if frequency == "monthly":
        # First trading day of each calendar month
        month_groups = {}
        for d in eligible:
            key = (d.year, d.month)
            if key not in month_groups:
                month_groups[key] = d
        dates = sorted(month_groups.values())
    elif frequency == "quarterly":
        # First trading day of each calendar quarter (Jan, Apr, Jul, Oct)
        quarter_groups = {}
        for d in eligible:
            q = (d.month - 1) // 3  # 0,1,2,3
            key = (d.year, q)
            if key not in quarter_groups:
                quarter_groups[key] = d
        dates = sorted(quarter_groups.values())
    else:
        raise ValueError(f"Unknown rebalance_frequency: {frequency}")

    return dates


# ---------------------------------------------------------------------------
# Single-period optimisation
# ---------------------------------------------------------------------------

def optimise_window(
    returns_window: pd.DataFrame,
    objective: str,
    min_weight: float,
    max_weight: float,
    risk_free_rate: float,
    tickers: List[str],
) -> Optional[np.ndarray]:
    """
    Optimise portfolio weights on a returns window.
    Returns None if optimisation fails (caller should fall back to equal weights).
    """
    n = len(tickers)
    mu = returns_window.mean().values * 252
    sigma = returns_window.cov().values * 252

    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]
    bounds = [(min_weight, max_weight)] * n
    x0 = np.ones(n) / n
    opts = {"ftol": 1e-10, "maxiter": 1000}

    if objective == "max_sharpe":
        def obj(w):
            ret = float(w @ mu)
            vol = float(np.sqrt(w @ sigma @ w))
            return -(ret - risk_free_rate) / (vol + 1e-12)
    elif objective == "min_variance":
        def obj(w):
            return float(w @ sigma @ w)
    else:
        raise ValueError(f"Unknown objective: {objective}")

    # Try a few random starts
    rng = np.random.default_rng(42)
    best = None
    for _ in range(5):
        x0_i = np.clip(rng.dirichlet(np.ones(n)), min_weight, max_weight)
        x0_i /= x0_i.sum()
        res = minimize(obj, x0_i, method="SLSQP", bounds=bounds,
                       constraints=constraints, options=opts)
        if best is None or (res.success and res.fun < best.fun):
            best = res

    if best is None or not best.success:
        return None

    w = np.clip(best.x, min_weight, max_weight)
    w /= w.sum()
    return w


# ---------------------------------------------------------------------------
# Performance metrics
# ---------------------------------------------------------------------------

def compute_summary_stats(
    cum_returns: pd.Series, risk_free_rate: float, trading_days_per_year: int = 252
) -> Dict[str, float]:
    """Compute summary statistics from a cumulative return series (starts at 1.0)."""
    if len(cum_returns) < 2:
        return {}
    daily_rets = cum_returns.pct_change().dropna()
    total_ret = float(cum_returns.iloc[-1] / cum_returns.iloc[0] - 1)
    n_days = len(daily_rets)
    ann_ret = float((1 + total_ret) ** (trading_days_per_year / max(n_days, 1)) - 1)
    ann_vol = float(daily_rets.std() * np.sqrt(trading_days_per_year))
    sharpe = (ann_ret - risk_free_rate) / ann_vol if ann_vol > 1e-10 else 0.0

    # Max drawdown
    roll_max = cum_returns.cummax()
    drawdown = (cum_returns - roll_max) / roll_max
    max_dd = float(drawdown.min())

    return {
        "total_return": round(total_ret, 6),
        "annualised_return": round(ann_ret, 6),
        "annualised_volatility": round(ann_vol, 6),
        "sharpe_ratio": round(sharpe, 6),
        "max_drawdown": round(max_dd, 6),
    }


def rolling_sharpe(
    daily_returns: pd.Series, risk_free_rate: float, window: int = 252
) -> pd.Series:
    """Compute rolling Sharpe ratio with a given window."""
    rolling_mean = daily_returns.rolling(window).mean() * 252
    rolling_std = daily_returns.rolling(window).std() * np.sqrt(252)
    rs = (rolling_mean - risk_free_rate) / rolling_std.replace(0, np.nan)
    return rs


# ---------------------------------------------------------------------------
# Static optimisation on full history
# ---------------------------------------------------------------------------

def static_optimisation(
    prices: pd.DataFrame,
    objective: str,
    min_weight: float,
    max_weight: float,
    risk_free_rate: float,
    tickers: List[str],
) -> Optional[np.ndarray]:
    daily_returns = prices.pct_change().dropna()
    return optimise_window(daily_returns, objective, min_weight, max_weight, risk_free_rate, tickers)


# ---------------------------------------------------------------------------
# Main walk-forward loop
# ---------------------------------------------------------------------------

def walk_forward(
    prices: pd.DataFrame,
    tickers: List[str],
    rebalance_dates: List[pd.Timestamp],
    lookback: int,
    objective: str,
    min_weight: float,
    max_weight: float,
    risk_free_rate: float,
) -> Tuple[Dict, Dict, Dict, Dict, float]:
    """
    Perform walk-forward optimisation.

    Returns:
        weight_history      : {date_str: {ticker: weight}}
        turnover_series     : {date_str: float}
        portfolio_values    : {date_str: float}  daily series starting at 1.0
        rolling_sharpe_dict : {date_str: float}
        avg_turnover        : float
    """
    n = len(tickers)
    daily_returns = prices.pct_change().dropna()
    all_dates = daily_returns.index

    weight_history: Dict[str, Dict[str, float]] = {}
    turnover_series: Dict[str, float] = {}

    # Initialise with equal weights
    current_weights = np.ones(n) / n
    prev_rebal_weights = current_weights.copy()

    # Tracking portfolio and equal-weight portfolio values
    portfolio_values = pd.Series(index=all_dates, dtype=float)
    ew_values = pd.Series(index=all_dates, dtype=float)

    port_val = 1.0
    ew_val = 1.0
    ew_weights = np.ones(n) / n  # equal weight, never changes

    # Current active weights (may drift)
    active_weights = current_weights.copy()
    active_ew_weights = ew_weights.copy()

    rebal_set = set(rebalance_dates)
    first_rebal = rebalance_dates[0] if rebalance_dates else None

    for date in all_dates:
        if first_rebal and date < first_rebal:
            # Before first rebalance: track equal weight only
            rets = daily_returns.loc[date].values
            ew_val *= (1 + float(active_ew_weights @ rets))
            ew_values[date] = ew_val
            portfolio_values[date] = 1.0  # not yet started
            continue

        # Apply today's returns with current weights (before any rebalancing)
        rets = daily_returns.loc[date].values

        # Portfolio drift
        asset_vals = active_weights * (1 + rets)
        port_val_new = asset_vals.sum()
        drifted_weights = asset_vals / (port_val_new + 1e-12)

        port_val *= (1 + float(active_weights @ rets))
        portfolio_values[date] = port_val

        ew_val *= (1 + float(active_ew_weights @ rets))
        ew_values[date] = ew_val

        # Rebalance if this is a rebalance date
        if date in rebal_set:
            # Compute turnover (vs drifted weights)
            turnover = 0.5 * float(np.sum(np.abs(drifted_weights - active_weights)))

            # Get the lookback window ending at this date
            window_mask = all_dates < date
            window_idx = np.where(window_mask)[0]
            if len(window_idx) >= lookback:
                window_start_idx = window_idx[-lookback]
                window_start = all_dates[window_start_idx]
                returns_window = daily_returns.loc[window_start:date].iloc[:-1]  # exclude today

                new_weights = optimise_window(
                    returns_window, objective, min_weight, max_weight, risk_free_rate, tickers
                )
                if new_weights is None:
                    sys.stderr.write(f"Warning: optimisation failed at {date}, using equal weights.\n")
                    new_weights = np.ones(n) / n
            else:
                new_weights = np.ones(n) / n

            # Compute turnover: difference between new target and drifted weights
            turnover = 0.5 * float(np.sum(np.abs(new_weights - drifted_weights)))
            turnover_series[date.strftime("%Y-%m-%d")] = round(turnover, 6)

            active_weights = new_weights.copy()
            weight_history[date.strftime("%Y-%m-%d")] = {
                t: round(float(w), 6) for t, w in zip(tickers, new_weights)
            }
        else:
            active_weights = drifted_weights

    # Rolling Sharpe (on rolling optimal portfolio)
    port_daily = portfolio_values.pct_change().dropna()
    rs = rolling_sharpe(port_daily, risk_free_rate, window=min(252, len(port_daily) // 2))

    rolling_sharpe_dict = {
        d.strftime("%Y-%m-%d"): round(float(v), 6)
        for d, v in rs.items()
        if not np.isnan(v)
    }

    avg_turn = float(np.mean(list(turnover_series.values()))) if turnover_series else 0.0

    return (
        weight_history,
        turnover_series,
        {d.strftime("%Y-%m-%d"): round(float(v), 6) for d, v in portfolio_values.items() if not np.isnan(v)},
        {d.strftime("%Y-%m-%d"): round(float(v), 6) for d, v in ew_values.items() if not np.isnan(v)},
        rolling_sharpe_dict,
        round(avg_turn, 6),
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Rolling portfolio optimiser")
    parser.add_argument("--tickers", required=True)
    parser.add_argument("--start_date", required=True)
    parser.add_argument("--end_date", required=True)
    parser.add_argument("--rebalance_frequency", required=True, choices=["monthly", "quarterly"])
    parser.add_argument("--lookback_window", type=int, default=252)
    parser.add_argument("--objective", required=True, choices=["max_sharpe", "min_variance"])
    parser.add_argument("--min_weight", type=float, default=0.0)
    parser.add_argument("--max_weight", type=float, default=1.0)
    parser.add_argument("--risk_free_rate", type=float, default=0.045)
    args = parser.parse_args()

    tickers = [t.strip().upper() for t in args.tickers.split(",") if t.strip()]
    if len(tickers) < 2:
        print(json.dumps({"error": "At least 2 tickers are required."}))
        sys.exit(1)

    # Fetch prices
    try:
        prices = fetch_prices(tickers, args.start_date, args.end_date)
    except Exception as exc:
        print(json.dumps({"error": f"Failed to download price data: {exc}"}))
        sys.exit(1)

    # Filter available tickers
    available = [t for t in tickers if t in prices.columns and prices[t].dropna().shape[0] > args.lookback_window]
    missing = [t for t in tickers if t not in available]
    if missing:
        sys.stderr.write(f"Warning: insufficient data for {missing}, excluding.\n")
    if len(available) < 2:
        print(json.dumps({"error": "Fewer than 2 tickers have sufficient price data."}))
        sys.exit(1)

    prices = prices[available].dropna()
    tickers = available
    n = len(tickers)

    trading_days = prices.index
    daily_returns = prices.pct_change().dropna()

    # Get rebalance dates
    rebalance_dates = get_rebalance_dates(trading_days, args.rebalance_frequency, args.lookback_window)
    if len(rebalance_dates) < 2:
        print(json.dumps({
            "error": (
                f"Not enough rebalance dates ({len(rebalance_dates)}) computed. "
                "Extend the date range or reduce the lookback_window."
            )
        }))
        sys.exit(1)

    # Walk-forward
    (
        weight_history,
        turnover_series,
        port_cum_rets,
        ew_cum_rets,
        rolling_sharpe_dict,
        avg_turnover,
    ) = walk_forward(
        prices=prices,
        tickers=tickers,
        rebalance_dates=rebalance_dates,
        lookback=args.lookback_window,
        objective=args.objective,
        min_weight=args.min_weight,
        max_weight=args.max_weight,
        risk_free_rate=args.risk_free_rate,
    )

    # Static optimal on full history
    static_w = static_optimisation(
        prices, args.objective, args.min_weight, args.max_weight, args.risk_free_rate, tickers
    )
    if static_w is None:
        static_w = np.ones(n) / n

    # Simulate static optimal portfolio returns
    static_val = 1.0
    static_cum_rets = {}
    for date in daily_returns.index:
        rets = daily_returns.loc[date].values
        static_val *= (1 + float(static_w @ rets))
        static_cum_rets[date.strftime("%Y-%m-%d")] = round(float(static_val), 6)

    # Summary statistics
    first_rebal = rebalance_dates[0].strftime("%Y-%m-%d")
    port_series = pd.Series({k: v for k, v in port_cum_rets.items() if k >= first_rebal})
    ew_series = pd.Series({k: v for k, v in ew_cum_rets.items() if k >= first_rebal})
    static_series = pd.Series({k: v for k, v in static_cum_rets.items() if k >= first_rebal})

    summary_stats = {
        "rolling_optimal": compute_summary_stats(port_series, args.risk_free_rate),
        "equal_weight": compute_summary_stats(ew_series, args.risk_free_rate),
        "static_optimal": compute_summary_stats(static_series, args.risk_free_rate),
    }

    # Final weights
    final_weights = {}
    if weight_history:
        last_date = max(weight_history.keys())
        final_weights = weight_history[last_date]

    output = {
        "asset_names": tickers,
        "weight_history": weight_history,
        "cumulative_return_series": port_cum_rets,
        "equal_weight_cumulative_return": ew_cum_rets,
        "static_optimal_cumulative_return": static_cum_rets,
        "turnover_series": turnover_series,
        "rolling_sharpe": rolling_sharpe_dict,
        "avg_turnover": avg_turnover,
        "final_weights": final_weights,
        "summary_stats": summary_stats,
        "rebalance_dates": [d.strftime("%Y-%m-%d") for d in rebalance_dates],
        "metadata": {
            "start_date": args.start_date,
            "end_date": args.end_date,
            "rebalance_frequency": args.rebalance_frequency,
            "lookback_window": args.lookback_window,
            "objective": args.objective,
            "num_rebalances": len(rebalance_dates),
            "risk_free_rate": args.risk_free_rate,
            "min_weight": args.min_weight,
            "max_weight": args.max_weight,
        },
    }

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
