#!/usr/bin/env python3
"""
Asset-Liability Model — portfolio-simulation skill
Computes funding ratio, duration mismatch, and Monte Carlo shortfall probability.
Prints a single JSON object to stdout.

Usage:
    python run_asset_liability_model.py \
        --tickers SPY,AGG \
        --weights 0.6,0.4 \
        --liability-amounts 50000,100000 \
        --liability-years 5,10 \
        --current-asset-value 120000 \
        --discount-rate 0.05
"""

import argparse
import json
import math
import sys
import traceback
from datetime import datetime, timedelta

import numpy as np


def _fail(msg, tb=None):
    out = {"error": msg}
    if tb:
        out["traceback"] = tb
    print(json.dumps(out))
    sys.exit(1)


def fetch_asset_params(tickers, start_date, end_date):
    """Fetch historical prices via yfinance and compute annualised return/vol/correlation."""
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

    return annual_returns.to_dict(), annual_vols.to_dict(), corr_matrix.to_dict()


def compute_pv_liabilities(liability_schedule, discount_rate):
    """Compute present value of liability cash flows."""
    pv = 0.0
    for item in liability_schedule:
        year = int(item["year"])
        amount = float(item["amount"])
        pv += amount / ((1 + discount_rate) ** year)
    return pv


def compute_liability_duration(liability_schedule, discount_rate):
    """Modified duration of the liability cash flow schedule."""
    pv = compute_pv_liabilities(liability_schedule, discount_rate)
    if pv <= 0:
        return 0.0
    macaulay = 0.0
    for item in liability_schedule:
        year = int(item["year"])
        amount = float(item["amount"])
        pv_cf = amount / ((1 + discount_rate) ** year)
        macaulay += year * pv_cf
    macaulay /= pv
    modified = macaulay / (1 + discount_rate)
    return modified


def compute_asset_duration_approx(tickers, weights, annual_returns, annual_vols, discount_rate):
    """
    Approximate asset duration as the weighted average of each asset's
    sensitivity to interest rates, proxied by: duration_i ≈ 1 / (annual_return_i + discount_rate).
    This is a rough heuristic; for precision, use actual bond durations.
    For equity-like assets, effective duration is typically low (1–3 years).
    """
    durations = []
    for t in tickers:
        r = annual_returns.get(t, 0.06)
        # Simple proxy: effective duration ≈ inverse of total return rate
        d = 1.0 / max(r + discount_rate, 0.01)
        durations.append(d)
    portfolio_duration = float(np.dot(weights, durations))
    return portfolio_duration


def cholesky_correlated_normals(corr_arr, n_assets, n_steps, n_sims):
    """Generate correlated standard normals via Cholesky decomposition."""
    corr_arr = (corr_arr + corr_arr.T) / 2 + np.eye(n_assets) * 1e-8
    L = np.linalg.cholesky(corr_arr)
    Z_ind = np.random.standard_normal((n_sims, n_steps, n_assets))
    return Z_ind @ L.T


def run_alm(params):
    tickers = params.get("tickers")
    weights_raw = params.get("weights")
    current_asset_value = float(params.get("current_asset_value"))
    liability_schedule = params.get("liability_schedule")
    discount_rate = float(params.get("discount_rate"))
    start_date = params.get("start_date")
    end_date = params.get("end_date")
    num_simulations = int(params.get("num_simulations", 1000))

    # Validate
    if not tickers or not weights_raw:
        _fail("tickers and weights are required.")
    if not liability_schedule:
        _fail("liability_schedule must contain at least one entry.")
    if current_asset_value <= 0:
        _fail("current_asset_value must be > 0.")
    if discount_rate <= 0 or discount_rate >= 1:
        _fail("discount_rate must be between 0 and 1 (exclusive).")
    if num_simulations < 100 or num_simulations > 50000:
        _fail("num_simulations must be between 100 and 50000.")

    weights = np.array([float(w) for w in weights_raw])
    if abs(weights.sum() - 1.0) > 0.001:
        _fail(f"weights must sum to 1.0 (got {weights.sum():.4f}).")
    n_assets = len(tickers)

    # Dates
    if end_date is None:
        end_date = datetime.today().strftime("%Y-%m-%d")
    if start_date is None:
        start_date = (datetime.today() - timedelta(days=5 * 365)).strftime("%Y-%m-%d")

    # Sort liability schedule by year
    liability_schedule = sorted(liability_schedule, key=lambda x: int(x["year"]))
    for item in liability_schedule:
        if int(item["year"]) < 1:
            _fail("All liability years must be >= 1.")
        if float(item["amount"]) <= 0:
            _fail("All liability amounts must be > 0.")

    liability_years = [int(x["year"]) for x in liability_schedule]
    max_year = max(liability_years)

    # Fetch historical params
    annual_returns, annual_vols, hist_corr = fetch_asset_params(tickers, start_date, end_date)

    mu = np.array([annual_returns[t] for t in tickers])
    sigma = np.array([annual_vols[t] for t in tickers])

    corr_arr = np.eye(n_assets)
    for i, ti in enumerate(tickers):
        for j, tj in enumerate(tickers):
            if i != j and ti in hist_corr and tj in hist_corr.get(ti, {}):
                corr_arr[i, j] = float(hist_corr[ti][tj])

    # Point-in-time metrics
    pv_liabilities = compute_pv_liabilities(liability_schedule, discount_rate)
    funding_ratio = current_asset_value / pv_liabilities if pv_liabilities > 0 else float("inf")
    asset_duration = compute_asset_duration_approx(tickers, weights, annual_returns, annual_vols, discount_rate)
    liability_duration = compute_liability_duration(liability_schedule, discount_rate)
    duration_gap = asset_duration - liability_duration

    # Build liability lookup: year -> amount
    liab_by_year = {int(x["year"]): float(x["amount"]) for x in liability_schedule}

    # Monte Carlo
    dt = 1.0
    drift = (mu - 0.5 * sigma ** 2) * dt
    diffusion = sigma * math.sqrt(dt)

    Z = cholesky_correlated_normals(corr_arr, n_assets, max_year, num_simulations)
    asset_gross_returns = np.exp(drift + diffusion * Z)  # (n_sims, max_year, n_assets)
    portfolio_gross_returns = (asset_gross_returns * weights).sum(axis=2)  # (n_sims, max_year)

    # Track asset values and remaining PV of liabilities
    asset_paths = np.zeros((num_simulations, max_year + 1))
    asset_paths[:, 0] = current_asset_value

    # Funding ratio at each year
    funding_ratio_paths = np.zeros((num_simulations, max_year + 1))
    funding_ratio_paths[:, 0] = funding_ratio

    shortfall_occurred = np.zeros(num_simulations, dtype=bool)

    for t in range(1, max_year + 1):
        # Grow assets
        new_assets = asset_paths[:, t - 1] * portfolio_gross_returns[:, t - 1]
        # Pay liability if due this year
        if t in liab_by_year:
            new_assets -= liab_by_year[t]
        asset_paths[:, t] = new_assets

        # Compute remaining PV of liabilities after year t
        remaining_pv = sum(
            float(liab_by_year[y]) / ((1 + discount_rate) ** (y - t))
            for y in liab_by_year if y > t
        )
        # Include current year liability if it was due (already paid)
        if remaining_pv > 0:
            fr = new_assets / remaining_pv
        else:
            fr = np.where(new_assets >= 0, float("inf"), -float("inf"))
            fr = new_assets  # use raw surplus when no future liabilities

        funding_ratio_paths[:, t] = fr if not isinstance(fr, np.ndarray) else fr
        # Shortfall: assets go negative (can't pay the liability)
        shortfall_occurred |= (new_assets < 0)

    prob_shortfall = float(np.mean(shortfall_occurred))

    # Terminal surplus/deficit at the last liability year
    terminal_surplus = asset_paths[:, max_year]
    surplus_percentiles = {}
    for p in [5, 25, 50, 75, 95]:
        surplus_percentiles[str(p)] = round(float(np.percentile(terminal_surplus, p)), 2)

    # Funding ratio series — cap inf/nan for JSON serialisation
    fr_series = {}
    for p in [5, 25, 50, 75, 95]:
        series_vals = []
        for t in range(max_year + 1):
            col = funding_ratio_paths[:, t]
            val = float(np.percentile(col, p))
            # Clip extreme values
            val = max(min(val, 100.0), -10.0)
            series_vals.append(round(val, 4))
        fr_series[str(p)] = series_vals

    result = {
        "funding_ratio": round(funding_ratio, 4),
        "pv_liabilities": round(pv_liabilities, 2),
        "asset_duration": round(asset_duration, 2),
        "liability_duration": round(liability_duration, 2),
        "duration_gap": round(duration_gap, 2),
        "probability_of_shortfall": round(prob_shortfall, 4),
        "surplus_percentiles": surplus_percentiles,
        "funding_ratio_series": fr_series,
        "liability_years": liability_years,
        "inputs_echo": {
            "tickers": tickers,
            "weights": weights.tolist(),
            "current_asset_value": current_asset_value,
            "discount_rate": discount_rate,
            "num_simulations": num_simulations,
            "max_liability_year": max_year,
        },
    }
    return result


def main():
    parser = argparse.ArgumentParser(description="Asset-liability model with Monte Carlo shortfall analysis.")
    parser.add_argument("--tickers", required=True, help="Comma-separated tickers, e.g. SPY,AGG")
    parser.add_argument("--weights", required=True, help="Comma-separated weights, e.g. 0.6,0.4")
    parser.add_argument("--liability-amounts", required=True, help="Comma-separated liability amounts, e.g. 50000,100000")
    parser.add_argument("--liability-years", required=True, help="Comma-separated year offsets for each liability, e.g. 5,10")
    parser.add_argument("--current-asset-value", type=float, required=True, help="Current total asset value")
    parser.add_argument("--discount-rate", type=float, default=0.05, help="Discount rate for PV of liabilities (default 0.05)")
    parser.add_argument("--start-date", default=None, help="Start date for historical estimation YYYY-MM-DD")
    parser.add_argument("--end-date", default=None, help="End date for historical estimation YYYY-MM-DD")
    parser.add_argument("--num-simulations", type=int, default=1000, help="Number of Monte Carlo simulations (default 1000)")
    args = parser.parse_args()

    tickers = [t.strip().upper() for t in args.tickers.split(",")]
    weights_raw = [float(w.strip()) for w in args.weights.split(",")]

    liability_amounts = [float(v.strip()) for v in args.liability_amounts.split(",")]
    liability_years = [int(v.strip()) for v in args.liability_years.split(",")]
    if len(liability_amounts) != len(liability_years):
        print(json.dumps({"error": "liability-amounts and liability-years must have the same length."}))
        sys.exit(1)
    liability_schedule = [{"year": y, "amount": a} for y, a in zip(liability_years, liability_amounts)]

    params = {
        "tickers": tickers,
        "weights": weights_raw,
        "liability_schedule": liability_schedule,
        "current_asset_value": args.current_asset_value,
        "discount_rate": args.discount_rate,
        "start_date": args.start_date,
        "end_date": args.end_date,
        "num_simulations": args.num_simulations,
    }

    try:
        result = run_alm(params)
        print(json.dumps(result, indent=2))
    except SystemExit:
        raise
    except Exception as e:
        _fail(str(e), traceback.format_exc())


if __name__ == "__main__":
    main()
