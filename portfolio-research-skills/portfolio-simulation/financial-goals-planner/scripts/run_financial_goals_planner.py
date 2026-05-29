#!/usr/bin/env python3
"""
Financial Goals Planner — portfolio-simulation skill
Parametric Monte Carlo for goal planning (no market data required).
Optionally fetches current inflation from FRED if FRED_API_KEY env var is set.
Prints a single JSON object to stdout.

Usage:
    python run_financial_goals_planner.py \
        --current-value 50000 \
        --monthly-contribution 500 \
        --goal-amount 500000 \
        --target-years 20 \
        --risk-profile moderate
"""

import argparse
import json
import math
import os
import sys
import traceback

import numpy as np

RISK_PROFILES = {
    "conservative": {"mu": 0.05, "sigma": 0.08},
    "moderate":     {"mu": 0.07, "sigma": 0.12},
    "aggressive":   {"mu": 0.09, "sigma": 0.16},
}


def _fail(msg, tb=None):
    out = {"error": msg}
    if tb:
        out["traceback"] = tb
    print(json.dumps(out))
    sys.exit(1)


def fetch_fred_inflation():
    """Try to fetch latest US CPI YoY rate from FRED. Returns float or None."""
    api_key = os.environ.get("FRED_API_KEY")
    if not api_key:
        return None
    try:
        import urllib.request
        url = (
            f"https://api.stlouisfed.org/fred/series/observations"
            f"?series_id=CPIAUCSL&api_key={api_key}&file_type=json"
            f"&sort_order=desc&limit=13"
        )
        with urllib.request.urlopen(url, timeout=5) as resp:
            data = json.loads(resp.read())
        obs = data.get("observations", [])
        if len(obs) < 13:
            return None
        latest = float(obs[0]["value"])
        year_ago = float(obs[12]["value"])
        return round((latest / year_ago) - 1, 4)
    except Exception:
        return None


def run_mc_single(current_value, monthly_contribution, target_years, mu, sigma, num_simulations, rng):
    """
    Run Monte Carlo for a single monthly_contribution level.
    Returns array of terminal values shape (num_simulations,) and percentile annual paths.
    Uses annual GBM steps with monthly contributions converted to annual.
    """
    annual_contribution = monthly_contribution * 12
    dt = 1.0
    drift = (mu - 0.5 * sigma ** 2) * dt
    diffusion = sigma * math.sqrt(dt)

    # Shape: (num_simulations, target_years)
    Z = rng.standard_normal((num_simulations, target_years))
    annual_gross_returns = np.exp(drift + diffusion * Z)

    paths = np.zeros((num_simulations, target_years + 1))
    paths[:, 0] = current_value

    for t in range(1, target_years + 1):
        paths[:, t] = paths[:, t - 1] * annual_gross_returns[:, t - 1] + annual_contribution

    return paths


def run_planner(params):
    current_value = float(params.get("current_value", 0))
    monthly_contribution = float(params.get("monthly_contribution", 0))
    goal_amount = float(params.get("goal_amount"))
    target_years = int(params.get("target_years"))
    risk_profile = str(params.get("risk_profile", "moderate")).lower()
    inflation_rate_input = float(params.get("inflation_rate", 0.03))
    num_simulations = int(params.get("num_simulations", 2000))

    # Validate
    if target_years < 1 or target_years > 50:
        _fail("target_years must be between 1 and 50.")
    if risk_profile not in RISK_PROFILES:
        _fail(f"risk_profile must be one of: {list(RISK_PROFILES.keys())}. Got: '{risk_profile}'")
    if current_value < 0:
        _fail("current_value must be >= 0.")
    if monthly_contribution < 0:
        _fail("monthly_contribution must be >= 0.")
    if goal_amount <= 0:
        _fail("goal_amount must be > 0.")
    if num_simulations < 100 or num_simulations > 50000:
        _fail("num_simulations must be between 100 and 50000.")

    # Try FRED for inflation, fall back to input
    fred_inflation = fetch_fred_inflation()
    inflation_rate = fred_inflation if fred_inflation is not None else inflation_rate_input

    # Inflation-adjusted goal (today's dollars)
    inflation_adjusted_goal = goal_amount / ((1 + inflation_rate) ** target_years)

    profile = RISK_PROFILES[risk_profile]
    mu = profile["mu"]
    sigma = profile["sigma"]

    rng = np.random.default_rng(seed=42)

    # --- Main simulation at stated contribution ---
    paths = run_mc_single(current_value, monthly_contribution, target_years, mu, sigma, num_simulations, rng)
    terminal_values = paths[:, -1]

    prob_success = float(np.mean(terminal_values >= inflation_adjusted_goal))
    median_terminal = float(np.median(terminal_values))
    shortfall = round(median_terminal - inflation_adjusted_goal, 2)

    # Percentile paths for charting
    percentiles = [5, 25, 50, 75, 95]
    projection_series = {}
    for p in percentiles:
        projection_series[str(p)] = [round(float(v), 2) for v in np.percentile(paths, p, axis=0)]

    # --- Contribution sweep to build probability-vs-contribution curve ---
    # Determine sweep range: from 0 to some upper bound that gives ~95% success
    sweep_points = 20
    max_sweep = monthly_contribution * 3 + 500  # generous upper bound
    if max_sweep < 100:
        max_sweep = 5000
    sweep_contributions = np.linspace(0, max_sweep, sweep_points)
    sweep_probs = []
    for mc in sweep_contributions:
        rng2 = np.random.default_rng(seed=42)
        p2 = run_mc_single(current_value, mc, target_years, mu, sigma, num_simulations, rng2)
        tv2 = p2[:, -1]
        sweep_probs.append(round(float(np.mean(tv2 >= inflation_adjusted_goal)), 4))

    # --- Find required monthly contribution for 90% success using binary search ---
    low, high = 0.0, max(monthly_contribution * 10, 50000.0)
    for _ in range(40):
        mid = (low + high) / 2
        rng3 = np.random.default_rng(seed=42)
        p3 = run_mc_single(current_value, mid, target_years, mu, sigma, num_simulations, rng3)
        tv3 = p3[:, -1]
        prob3 = float(np.mean(tv3 >= inflation_adjusted_goal))
        if prob3 < 0.90:
            low = mid
        else:
            high = mid
    required_monthly_for_90pct = round((low + high) / 2, 2)

    result = {
        "probability_of_success": round(prob_success, 4),
        "median_terminal_value": round(median_terminal, 2),
        "required_monthly_for_90pct": required_monthly_for_90pct,
        "shortfall_at_median": shortfall,
        "inflation_adjusted_goal": round(inflation_adjusted_goal, 2),
        "projection_series": projection_series,
        "contribution_sweep": {
            "monthly_contributions": [round(float(c), 2) for c in sweep_contributions],
            "success_probabilities": sweep_probs,
        },
        "inflation_rate_used": inflation_rate,
        "risk_profile_used": {"mu": mu, "sigma": sigma},
        "inputs_echo": {
            "current_value": current_value,
            "monthly_contribution": monthly_contribution,
            "goal_amount": goal_amount,
            "target_years": target_years,
            "risk_profile": risk_profile,
            "num_simulations": num_simulations,
        },
    }
    return result


def main():
    parser = argparse.ArgumentParser(description="Financial goals planner via Monte Carlo simulation.")
    parser.add_argument("--current-value", type=float, required=True, help="Current portfolio value")
    parser.add_argument("--monthly-contribution", type=float, required=True, help="Monthly contribution amount")
    parser.add_argument("--goal-amount", type=float, required=True, help="Target goal amount")
    parser.add_argument("--target-years", type=int, required=True, help="Years to reach goal")
    parser.add_argument("--risk-profile", default="moderate", choices=["conservative", "moderate", "aggressive"],
                        help="Risk profile (default moderate)")
    parser.add_argument("--inflation-rate", type=float, default=0.03, help="Annual inflation rate (default 0.03)")
    parser.add_argument("--num-simulations", type=int, default=2000, help="Number of simulations (default 2000)")
    args = parser.parse_args()

    params = {
        "current_value": args.current_value,
        "monthly_contribution": args.monthly_contribution,
        "goal_amount": args.goal_amount,
        "target_years": args.target_years,
        "risk_profile": args.risk_profile,
        "inflation_rate": args.inflation_rate,
        "num_simulations": args.num_simulations,
    }

    try:
        result = run_planner(params)
        print(json.dumps(result, indent=2))
    except SystemExit:
        raise
    except Exception as e:
        _fail(str(e), traceback.format_exc())


if __name__ == "__main__":
    main()
