#!/usr/bin/env python3
"""
run_efficient_frontier.py
Simulates random portfolios and computes the efficient frontier.
Prints a JSON object to stdout.

Usage:
    python run_efficient_frontier.py \
        --tickers "AAPL,MSFT,GOOGL" \
        --start_date "2020-01-01" \
        --end_date "2024-12-31" \
        --num_portfolios 5000 \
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
    """Download adjusted closing prices for all tickers."""
    try:
        data = yf.download(tickers, start=start_date, end=end_date, auto_adjust=True, progress=False)
    except Exception as e:
        print(json.dumps({"error": f"Price download failed: {str(e)}"}))
        sys.exit(1)
    if isinstance(data.columns, pd.MultiIndex):
        prices = data["Close"]
    else:
        prices = data[["Close"]] if "Close" in data.columns else data
    prices = prices.dropna(how="all")
    return prices


# ---------------------------------------------------------------------------
# Portfolio statistics helpers
# ---------------------------------------------------------------------------

def compute_annualised_stats(
    prices: pd.DataFrame, trading_days: int = 252
) -> Tuple[np.ndarray, np.ndarray]:
    """Return annualised mean returns and covariance matrix as numpy arrays."""
    daily_returns = prices.pct_change().dropna()
    mean_returns = daily_returns.mean() * trading_days
    cov_matrix = daily_returns.cov() * trading_days
    return mean_returns.values, cov_matrix.values


def portfolio_stats(
    weights: np.ndarray,
    mean_returns: np.ndarray,
    cov_matrix: np.ndarray,
    risk_free_rate: float,
) -> Tuple[float, float, float]:
    """Return (expected_return, volatility, sharpe_ratio) for a weight vector."""
    port_return = float(np.dot(weights, mean_returns))
    port_vol = float(np.sqrt(weights @ cov_matrix @ weights))
    sharpe = (port_return - risk_free_rate) / port_vol if port_vol > 1e-10 else 0.0
    return port_return, port_vol, sharpe


def weights_to_dict(weights: np.ndarray, tickers: List[str]) -> Dict[str, float]:
    return {t: round(float(w), 6) for t, w in zip(tickers, weights)}


# ---------------------------------------------------------------------------
# Monte Carlo simulation
# ---------------------------------------------------------------------------

def simulate_portfolios(
    num_portfolios: int,
    mean_returns: np.ndarray,
    cov_matrix: np.ndarray,
    risk_free_rate: float,
    min_weight: float,
    max_weight: float,
    tickers: List[str],
    rng: np.random.Generator,
) -> List[Dict[str, Any]]:
    """Generate random portfolios respecting weight constraints."""
    n = len(tickers)
    results = []

    for _ in range(num_portfolios):
        # Draw random weights from Dirichlet, then clip to [min_weight, max_weight]
        raw = rng.dirichlet(np.ones(n))
        # Clip to [min_weight, max_weight] and renormalise
        clipped = np.clip(raw, min_weight, max_weight)
        total = clipped.sum()
        if total < 1e-10:
            clipped = np.ones(n) / n
        else:
            clipped /= total

        ret, vol, sharpe = portfolio_stats(clipped, mean_returns, cov_matrix, risk_free_rate)
        results.append(
            {
                "weights": weights_to_dict(clipped, tickers),
                "expected_return": round(ret, 6),
                "volatility": round(vol, 6),
                "sharpe_ratio": round(sharpe, 6),
            }
        )
    return results


# ---------------------------------------------------------------------------
# Scipy optimisation
# ---------------------------------------------------------------------------

def build_constraints_and_bounds(
    n: int, min_weight: float, max_weight: float
) -> Tuple[List[Dict], List[Tuple[float, float]]]:
    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]
    bounds = [(min_weight, max_weight)] * n
    return constraints, bounds


def optimise_min_variance(
    mean_returns: np.ndarray,
    cov_matrix: np.ndarray,
    risk_free_rate: float,
    min_weight: float,
    max_weight: float,
    tickers: List[str],
) -> Dict[str, Any]:
    n = len(tickers)
    constraints, bounds = build_constraints_and_bounds(n, min_weight, max_weight)

    def objective(w):
        return float(w @ cov_matrix @ w)

    x0 = np.ones(n) / n
    result = minimize(
        objective,
        x0,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={"ftol": 1e-12, "maxiter": 1000},
    )
    w = result.x
    ret, vol, sharpe = portfolio_stats(w, mean_returns, cov_matrix, risk_free_rate)
    return {
        "weights": weights_to_dict(w, tickers),
        "expected_return": round(ret, 6),
        "volatility": round(vol, 6),
        "sharpe_ratio": round(sharpe, 6),
        "optimization_status": "success" if result.success else f"failed: {result.message}",
    }


def optimise_max_sharpe(
    mean_returns: np.ndarray,
    cov_matrix: np.ndarray,
    risk_free_rate: float,
    min_weight: float,
    max_weight: float,
    tickers: List[str],
) -> Dict[str, Any]:
    n = len(tickers)
    constraints, bounds = build_constraints_and_bounds(n, min_weight, max_weight)

    def neg_sharpe(w):
        ret = float(np.dot(w, mean_returns))
        vol = float(np.sqrt(w @ cov_matrix @ w))
        return -(ret - risk_free_rate) / (vol + 1e-12)

    x0 = np.ones(n) / n
    result = minimize(
        neg_sharpe,
        x0,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={"ftol": 1e-12, "maxiter": 1000},
    )
    w = result.x
    ret, vol, sharpe = portfolio_stats(w, mean_returns, cov_matrix, risk_free_rate)
    return {
        "weights": weights_to_dict(w, tickers),
        "expected_return": round(ret, 6),
        "volatility": round(vol, 6),
        "sharpe_ratio": round(sharpe, 6),
        "optimization_status": "success" if result.success else f"failed: {result.message}",
    }


# ---------------------------------------------------------------------------
# Efficient frontier extraction
# ---------------------------------------------------------------------------

def extract_efficient_frontier(
    simulated: List[Dict[str, Any]], num_buckets: int = 100
) -> List[Dict[str, Any]]:
    """Filter simulated portfolios to approximate the efficient frontier.

    For each volatility bucket, keep only the portfolio with the highest return.
    """
    if not simulated:
        return []

    vols = np.array([p["volatility"] for p in simulated])
    rets = np.array([p["expected_return"] for p in simulated])

    min_vol, max_vol = vols.min(), vols.max()
    if max_vol - min_vol < 1e-10:
        return simulated[:1]

    bucket_size = (max_vol - min_vol) / num_buckets
    frontier = {}

    for p in simulated:
        bucket = int((p["volatility"] - min_vol) / bucket_size)
        bucket = min(bucket, num_buckets - 1)
        if bucket not in frontier or p["expected_return"] > frontier[bucket]["expected_return"]:
            frontier[bucket] = p

    frontier_list = sorted(frontier.values(), key=lambda x: x["volatility"])
    return frontier_list


# ---------------------------------------------------------------------------
# Equal-weight portfolio
# ---------------------------------------------------------------------------

def equal_weight_portfolio(
    mean_returns: np.ndarray,
    cov_matrix: np.ndarray,
    risk_free_rate: float,
    tickers: List[str],
) -> Dict[str, Any]:
    n = len(tickers)
    w = np.ones(n) / n
    ret, vol, sharpe = portfolio_stats(w, mean_returns, cov_matrix, risk_free_rate)
    return {
        "weights": weights_to_dict(w, tickers),
        "expected_return": round(ret, 6),
        "volatility": round(vol, 6),
        "sharpe_ratio": round(sharpe, 6),
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Efficient frontier builder")
    parser.add_argument("--tickers", required=True, help="Comma-separated ticker list")
    parser.add_argument("--start_date", required=True)
    parser.add_argument("--end_date", required=True)
    parser.add_argument("--num_portfolios", type=int, default=5000)
    parser.add_argument("--min_weight", type=float, default=0.0)
    parser.add_argument("--max_weight", type=float, default=1.0)
    parser.add_argument("--allow_short", action="store_true")
    parser.add_argument("--risk_free_rate", type=float, default=0.045)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    tickers = [t.strip().upper() for t in args.tickers.split(",") if t.strip()]
    if len(tickers) < 2:
        print(json.dumps({"error": "At least 2 tickers are required."}))
        sys.exit(1)

    min_weight = -1.0 if args.allow_short else args.min_weight
    max_weight = args.max_weight

    # Fetch prices
    try:
        prices = fetch_prices(tickers, args.start_date, args.end_date)
    except Exception as exc:
        print(json.dumps({"error": f"Failed to download price data: {exc}"}))
        sys.exit(1)

    # Drop tickers with no data
    available = [t for t in tickers if t in prices.columns and prices[t].dropna().shape[0] > 10]
    missing = [t for t in tickers if t not in available]
    if missing:
        sys.stderr.write(f"Warning: no data for tickers {missing}, excluding them.\n")
    if len(available) < 2:
        print(json.dumps({"error": "Fewer than 2 tickers have valid price data."}))
        sys.exit(1)
    prices = prices[available].dropna()
    tickers = available

    num_days = len(prices)
    if num_days < 30:
        sys.stderr.write(
            f"Warning: only {num_days} trading days available; results may be unreliable.\n"
        )

    # Compute statistics
    mean_returns, cov_matrix = compute_annualised_stats(prices)

    # Per-asset stats
    annual_returns = {t: round(float(r), 6) for t, r in zip(tickers, mean_returns)}
    annual_vols = {
        t: round(float(np.sqrt(cov_matrix[i, i])), 6) for i, t in enumerate(tickers)
    }

    # Correlation matrix
    daily_returns = prices.pct_change().dropna()
    corr = daily_returns.corr()
    correlation_matrix = {
        t1: {t2: round(float(corr.loc[t1, t2]), 4) for t2 in tickers} for t1 in tickers
    }

    # Monte Carlo simulation
    rng = np.random.default_rng(args.seed)
    simulated = simulate_portfolios(
        args.num_portfolios,
        mean_returns,
        cov_matrix,
        args.risk_free_rate,
        min_weight,
        max_weight,
        tickers,
        rng,
    )

    # Efficient frontier
    frontier = extract_efficient_frontier(simulated)

    # Optimised portfolios
    min_var = optimise_min_variance(
        mean_returns, cov_matrix, args.risk_free_rate, min_weight, max_weight, tickers
    )
    max_sharpe = optimise_max_sharpe(
        mean_returns, cov_matrix, args.risk_free_rate, min_weight, max_weight, tickers
    )
    eq_weight = equal_weight_portfolio(mean_returns, cov_matrix, args.risk_free_rate, tickers)

    output = {
        "asset_names": tickers,
        "annual_returns": annual_returns,
        "annual_volatilities": annual_vols,
        "correlation_matrix": correlation_matrix,
        "simulated_portfolios": simulated,
        "efficient_frontier_portfolios": frontier,
        "min_variance_portfolio": min_var,
        "max_sharpe_portfolio": max_sharpe,
        "equal_weight_portfolio": eq_weight,
        "metadata": {
            "start_date": args.start_date,
            "end_date": args.end_date,
            "num_trading_days": num_days,
            "num_portfolios_simulated": len(simulated),
            "risk_free_rate": args.risk_free_rate,
            "min_weight": min_weight,
            "max_weight": max_weight,
        },
    }

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
