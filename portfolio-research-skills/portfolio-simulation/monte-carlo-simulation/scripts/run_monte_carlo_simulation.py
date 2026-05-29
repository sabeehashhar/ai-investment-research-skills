#!/usr/bin/env python3
"""
Monte Carlo Simulation — portfolio-simulation skill
Prints a single JSON object to stdout.

Usage:
    python run_monte_carlo_simulation.py \
        --tickers SPY,AGG \
        --weights 0.6,0.4 \
        --years 20 \
        --num-simulations 1000 \
        --initial-value 100000
"""

import argparse
import json
import sys
import traceback
import math
from datetime import datetime, timedelta

import numpy as np


def _fail(msg, tb=None):
    out = {"error": msg}
    if tb:
        out["traceback"] = tb
    print(json.dumps(out))
    sys.exit(1)


def fetch_historical_params(tickers, start_date, end_date):
    """Fetch adjusted close prices via yfinance and compute annualised return/vol/correlation."""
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

    prices = prices.dropna()
    if len(prices) < 30:
        _fail(f"Insufficient price history for tickers {tickers} between {start_date} and {end_date}.")

    daily_returns = prices.pct_change().dropna()
    annual_returns = (1 + daily_returns.mean()) ** 252 - 1
    annual_vols = daily_returns.std() * math.sqrt(252)
    corr_matrix = daily_returns.corr()

    expected_returns = annual_returns.to_dict()
    volatilities = annual_vols.to_dict()
    correlation = corr_matrix.to_dict()
    return expected_returns, volatilities, correlation


def cholesky_correlated_normals(corr_matrix_arr, n_assets, n_steps, n_sims):
    """
    Generate correlated standard normals using Cholesky decomposition.
    Returns array of shape (n_sims, n_steps, n_assets).
    """
    L = np.linalg.cholesky(corr_matrix_arr)
    # Independent standard normals: (n_sims, n_steps, n_assets)
    Z_ind = np.random.standard_normal((n_sims, n_steps, n_assets))
    # Correlate: Z_corr[i,t] = L @ Z_ind[i,t]
    Z_corr = Z_ind @ L.T  # shape: (n_sims, n_steps, n_assets)
    return Z_corr


def run_simulation(params):
    tickers = params.get("tickers")
    weights_raw = params.get("weights")
    expected_returns_override = params.get("expected_returns", {})
    volatilities_override = params.get("volatilities", {})
    correlation_override = params.get("correlation_matrix", {})
    years = int(params.get("years", 10))
    num_simulations = int(params.get("num_simulations", 1000))
    initial_value = float(params.get("initial_value", 100000))
    annual_contribution = float(params.get("annual_contribution", 0))
    withdrawal_rate = float(params.get("withdrawal_rate", 0))
    target_value = params.get("target_value")
    start_date = params.get("start_date")
    end_date = params.get("end_date")

    # Validate
    if years < 1 or years > 50:
        _fail("years must be between 1 and 50.")
    if num_simulations < 100 or num_simulations > 50000:
        _fail("num_simulations must be between 100 and 50000.")
    if withdrawal_rate < 0 or withdrawal_rate >= 1:
        _fail("withdrawal_rate must be in [0, 1).")

    # Determine date range for historical estimation
    if end_date is None:
        end_date = datetime.today().strftime("%Y-%m-%d")
    if start_date is None:
        start_dt = datetime.today() - timedelta(days=5 * 365)
        start_date = start_dt.strftime("%Y-%m-%d")

    # Build asset list and weights
    if tickers is not None:
        if weights_raw is None:
            _fail("weights must be provided alongside tickers.")
        weights = np.array([float(w) for w in weights_raw])
        if abs(weights.sum() - 1.0) > 0.001:
            _fail(f"weights must sum to 1.0 (got {weights.sum():.4f}).")

        # Fetch historical params
        hist_returns, hist_vols, hist_corr = fetch_historical_params(tickers, start_date, end_date)

        # Apply overrides
        mu = np.array([float(expected_returns_override.get(t, hist_returns[t])) for t in tickers])
        sigma = np.array([float(volatilities_override.get(t, hist_vols[t])) for t in tickers])

        n_assets = len(tickers)
        corr_arr = np.eye(n_assets)
        for i, ti in enumerate(tickers):
            for j, tj in enumerate(tickers):
                if i == j:
                    corr_arr[i, j] = 1.0
                elif correlation_override and ti in correlation_override and tj in correlation_override[ti]:
                    corr_arr[i, j] = float(correlation_override[ti][tj])
                elif ti in hist_corr and tj in hist_corr[ti]:
                    corr_arr[i, j] = float(hist_corr[ti][tj])

    else:
        # No tickers — require explicit return/vol inputs
        if not expected_returns_override or not volatilities_override:
            _fail("When tickers are not provided, expected_returns and volatilities are required.")

        tickers = list(expected_returns_override.keys())
        n_assets = len(tickers)

        if weights_raw is None:
            weights = np.array([1.0 / n_assets] * n_assets)
        else:
            weights = np.array([float(w) for w in weights_raw])
            if abs(weights.sum() - 1.0) > 0.001:
                _fail(f"weights must sum to 1.0 (got {weights.sum():.4f}).")

        mu = np.array([float(expected_returns_override[t]) for t in tickers])
        sigma = np.array([float(volatilities_override[t]) for t in tickers])

        corr_arr = np.eye(n_assets)
        if correlation_override:
            for i, ti in enumerate(tickers):
                for j, tj in enumerate(tickers):
                    if i != j and ti in correlation_override and tj in correlation_override.get(ti, {}):
                        corr_arr[i, j] = float(correlation_override[ti][tj])

    # Ensure correlation matrix is positive semi-definite
    eigenvalues = np.linalg.eigvalsh(corr_arr)
    if eigenvalues.min() < -1e-8:
        _fail("Correlation matrix is not positive semi-definite. Check inputs.")
    # Clip tiny negatives from numerical noise
    corr_arr = (corr_arr + corr_arr.T) / 2
    corr_arr += np.eye(n_assets) * 1e-8

    # ---- Monte Carlo Simulation ----
    dt = 1.0  # annual steps
    n_steps = years

    # GBM drift and diffusion per asset
    drift = (mu - 0.5 * sigma ** 2) * dt  # shape (n_assets,)
    diffusion = sigma * math.sqrt(dt)       # shape (n_assets,)

    # Generate correlated normals: (n_sims, n_steps, n_assets)
    Z = cholesky_correlated_normals(corr_arr, n_assets, n_steps, num_simulations)

    # Asset log-returns per step: (n_sims, n_steps, n_assets)
    log_returns = drift + diffusion * Z

    # Asset gross returns: (n_sims, n_steps, n_assets)
    asset_gross_returns = np.exp(log_returns)

    # Portfolio blended return per step using weights: (n_sims, n_steps)
    portfolio_gross_returns = (asset_gross_returns * weights).sum(axis=2)

    # Simulate portfolio values including contributions/withdrawals
    # paths shape: (n_sims, n_steps+1)
    paths = np.zeros((num_simulations, n_steps + 1))
    paths[:, 0] = initial_value

    ruin_flags = np.zeros(num_simulations, dtype=bool)

    for t in range(1, n_steps + 1):
        prev = paths[:, t - 1].copy()
        # Apply return
        grown = prev * portfolio_gross_returns[:, t - 1]
        # Apply withdrawal
        if withdrawal_rate > 0:
            grown = grown * (1 - withdrawal_rate)
        # Apply contribution
        if annual_contribution > 0:
            grown = grown + annual_contribution
        # Floor at zero (ruin)
        ruined_this_step = (grown <= 0) & ~ruin_flags
        ruin_flags |= (grown <= 0)
        grown = np.maximum(grown, 0.0)
        paths[:, t] = grown

    # Compute percentile paths
    percentiles = [5, 25, 50, 75, 95]
    percentile_paths = {}
    for p in percentiles:
        path_vals = np.percentile(paths, p, axis=0)
        percentile_paths[str(p)] = [round(float(v), 2) for v in path_vals]

    terminal_values = paths[:, -1]
    median_terminal = float(np.median(terminal_values))
    mean_terminal = float(np.mean(terminal_values))
    std_terminal = float(np.std(terminal_values))
    min_terminal = float(np.min(terminal_values))
    max_terminal = float(np.max(terminal_values))

    # CAGR at median
    if initial_value > 0 and median_terminal > 0:
        cagr_median = float((median_terminal / initial_value) ** (1.0 / years) - 1)
    else:
        cagr_median = 0.0

    # Probability of reaching target
    prob_target = None
    if target_value is not None:
        prob_target = float(np.mean(terminal_values >= float(target_value)))

    # Probability of ruin
    prob_ruin = None
    if withdrawal_rate > 0:
        prob_ruin = float(np.mean(ruin_flags))

    result = {
        "percentile_paths": percentile_paths,
        "probability_of_reaching_target": prob_target,
        "probability_of_ruin": prob_ruin,
        "median_terminal_value": round(median_terminal, 2),
        "mean_terminal_value": round(mean_terminal, 2),
        "cagr_median": round(cagr_median, 6),
        "paths_summary_stats": {
            "std_terminal": round(std_terminal, 2),
            "min_terminal": round(min_terminal, 2),
            "max_terminal": round(max_terminal, 2),
        },
        "inputs_used": {
            "tickers": tickers,
            "weights": weights.tolist(),
            "mu_annual": mu.tolist(),
            "sigma_annual": sigma.tolist(),
            "years": years,
            "num_simulations": num_simulations,
            "initial_value": initial_value,
            "annual_contribution": annual_contribution,
            "withdrawal_rate": withdrawal_rate,
        },
    }
    return result


def main():
    parser = argparse.ArgumentParser(description="Monte Carlo portfolio simulation.")
    parser.add_argument("--tickers", default=None, help="Comma-separated tickers, e.g. SPY,AGG")
    parser.add_argument("--weights", required=True, help="Comma-separated weights, e.g. 0.6,0.4")
    parser.add_argument("--years", type=int, default=20, help="Simulation horizon in years (default 20)")
    parser.add_argument("--num-simulations", type=int, default=1000, help="Number of simulations (default 1000)")
    parser.add_argument("--initial-value", type=float, default=100000.0, help="Initial portfolio value (default 100000)")
    parser.add_argument("--annual-contribution", type=float, default=0.0, help="Annual contribution amount (default 0)")
    parser.add_argument("--withdrawal-rate", type=float, default=0.0, help="Annual withdrawal rate as decimal (default 0)")
    parser.add_argument("--target-value", type=float, default=None, help="Target terminal value for probability calculation")
    parser.add_argument("--start-date", default=None, help="Start date for historical parameter estimation YYYY-MM-DD")
    parser.add_argument("--end-date", default=None, help="End date for historical parameter estimation YYYY-MM-DD")
    parser.add_argument("--expected-returns", default=None, help="Comma-separated expected annual returns (parallel to tickers)")
    parser.add_argument("--volatilities", default=None, help="Comma-separated annual volatilities (parallel to tickers)")
    args = parser.parse_args()

    tickers = [t.strip().upper() for t in args.tickers.split(",")] if args.tickers else None
    weights_raw = [float(w.strip()) for w in args.weights.split(",")]

    # Build expected_returns and volatilities overrides if provided
    expected_returns_override = {}
    volatilities_override = {}
    if args.expected_returns and tickers:
        er_values = [float(v.strip()) for v in args.expected_returns.split(",")]
        if len(er_values) == len(tickers):
            expected_returns_override = dict(zip(tickers, er_values))
    if args.volatilities and tickers:
        vol_values = [float(v.strip()) for v in args.volatilities.split(",")]
        if len(vol_values) == len(tickers):
            volatilities_override = dict(zip(tickers, vol_values))

    params = {
        "tickers": tickers,
        "weights": weights_raw,
        "years": args.years,
        "num_simulations": args.num_simulations,
        "initial_value": args.initial_value,
        "annual_contribution": args.annual_contribution,
        "withdrawal_rate": args.withdrawal_rate,
        "target_value": args.target_value,
        "start_date": args.start_date,
        "end_date": args.end_date,
        "expected_returns": expected_returns_override,
        "volatilities": volatilities_override,
    }

    try:
        result = run_simulation(params)
        print(json.dumps(result, indent=2))
    except SystemExit:
        raise
    except Exception as e:
        _fail(str(e), traceback.format_exc())


if __name__ == "__main__":
    main()
