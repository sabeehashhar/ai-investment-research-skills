#!/usr/bin/env python3
"""
run_portfolio_optimizer.py
Find the optimal portfolio weights for a given objective.
Prints a JSON object to stdout.

Usage:
    python run_portfolio_optimizer.py \
        --tickers "SPY,AGG,GLD,VNQ" \
        --start_date "2020-01-01" \
        --end_date "2024-12-31" \
        --objective "max_sharpe" \
        --min_weight 0.0 \
        --max_weight 1.0 \
        --risk_free_rate 0.045

Objectives:
    max_sharpe      Maximise Sharpe ratio
    min_variance    Minimise portfolio variance
    max_return      Maximise return (requires --target_volatility)
    risk_parity     Equal risk contribution from each asset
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
    from scipy.optimize import minimize, Bounds, LinearConstraint
except ImportError:
    print(json.dumps({"error": "scipy is not installed. Run: pip install scipy"}))
    sys.exit(1)

VALID_OBJECTIVES = {"max_sharpe", "min_variance", "max_return", "risk_parity"}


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
# Statistics helpers
# ---------------------------------------------------------------------------

def compute_stats(prices: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
    daily = prices.pct_change().dropna()
    mean_ret = daily.mean().values * 252
    cov = daily.cov().values * 252
    return mean_ret, cov


def portfolio_stats(
    w: np.ndarray, mu: np.ndarray, sigma: np.ndarray, rf: float
) -> Tuple[float, float, float]:
    ret = float(w @ mu)
    vol = float(np.sqrt(w @ sigma @ w))
    sharpe = (ret - rf) / vol if vol > 1e-10 else 0.0
    return ret, vol, sharpe


def risk_contributions(w: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    """Fractional risk contributions: RC_i = w_i*(Σw)_i / (w'Σw)."""
    port_var = float(w @ sigma @ w)
    if port_var < 1e-14:
        return np.ones(len(w)) / len(w)
    marginal = sigma @ w
    rc = w * marginal / port_var
    return rc


def weights_to_dict(w: np.ndarray, tickers: List[str]) -> Dict[str, float]:
    return {t: round(float(v), 6) for t, v in zip(tickers, w)}


# ---------------------------------------------------------------------------
# Objective functions
# ---------------------------------------------------------------------------

def obj_max_sharpe(w: np.ndarray, mu: np.ndarray, sigma: np.ndarray, rf: float) -> float:
    ret = float(w @ mu)
    vol = float(np.sqrt(w @ sigma @ w))
    return -(ret - rf) / (vol + 1e-12)


def obj_min_variance(w: np.ndarray, sigma: np.ndarray) -> float:
    return float(w @ sigma @ w)


def obj_max_return(w: np.ndarray, mu: np.ndarray) -> float:
    return -float(w @ mu)


def obj_risk_parity(w: np.ndarray, sigma: np.ndarray) -> float:
    """Minimise sum of squared differences of risk contributions."""
    port_var = float(w @ sigma @ w)
    if port_var < 1e-14:
        return 0.0
    marginal = sigma @ w
    rc = w * marginal / port_var
    n = len(w)
    target = 1.0 / n
    return float(np.sum((rc - target) ** 2))


# ---------------------------------------------------------------------------
# Constraint helpers
# ---------------------------------------------------------------------------

def base_constraints(n: int) -> List[Dict]:
    return [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]


def base_bounds(n: int, min_w: float, max_w: float) -> List[Tuple[float, float]]:
    return [(min_w, max_w)] * n


# ---------------------------------------------------------------------------
# Optimiser dispatch
# ---------------------------------------------------------------------------

def run_optimisation(
    objective: str,
    mu: np.ndarray,
    sigma: np.ndarray,
    rf: float,
    n: int,
    min_weight: float,
    max_weight: float,
    target_return: Optional[float],
    target_volatility: Optional[float],
) -> Tuple[np.ndarray, bool, str, float]:
    """Return (weights, success, message, objective_value)."""
    constraints = base_constraints(n)
    bounds = base_bounds(n, min_weight, max_weight)
    x0 = np.ones(n) / n
    opts = {"ftol": 1e-12, "maxiter": 2000}

    if objective == "max_sharpe":
        if target_return is not None:
            constraints.append(
                {"type": "ineq", "fun": lambda w, r=target_return: float(w @ mu) - r}
            )
        if target_volatility is not None:
            constraints.append(
                {
                    "type": "ineq",
                    "fun": lambda w, v=target_volatility: v - float(np.sqrt(w @ sigma @ w)),
                }
            )
        res = minimize(
            obj_max_sharpe,
            x0,
            args=(mu, sigma, rf),
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options=opts,
        )
        return res.x, res.success, res.message, float(res.fun)

    elif objective == "min_variance":
        if target_return is not None:
            constraints.append(
                {"type": "ineq", "fun": lambda w, r=target_return: float(w @ mu) - r}
            )
        res = minimize(
            obj_min_variance,
            x0,
            args=(sigma,),
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options=opts,
        )
        return res.x, res.success, res.message, float(res.fun)

    elif objective == "max_return":
        if target_volatility is not None:
            constraints.append(
                {
                    "type": "ineq",
                    "fun": lambda w, v=target_volatility: v - float(np.sqrt(w @ sigma @ w)),
                }
            )
        res = minimize(
            obj_max_return,
            x0,
            args=(mu,),
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options=opts,
        )
        return res.x, res.success, res.message, float(res.fun)

    elif objective == "risk_parity":
        # Use multiple random starts for risk parity (non-convex)
        best_res = None
        rng = np.random.default_rng(42)
        for _ in range(10):
            x0 = rng.dirichlet(np.ones(n))
            res = minimize(
                obj_risk_parity,
                x0,
                args=(sigma,),
                method="SLSQP",
                bounds=bounds,
                constraints=constraints,
                options=opts,
            )
            if best_res is None or (res.success and res.fun < best_res.fun):
                best_res = res
        if best_res is None:
            best_res = minimize(
                obj_risk_parity,
                np.ones(n) / n,
                args=(sigma,),
                method="SLSQP",
                bounds=bounds,
                constraints=constraints,
                options=opts,
            )
        return best_res.x, best_res.success, best_res.message, float(best_res.fun)

    else:
        raise ValueError(f"Unknown objective: {objective}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Portfolio optimiser")
    parser.add_argument("--tickers", required=True)
    parser.add_argument("--start_date", required=True)
    parser.add_argument("--end_date", required=True)
    parser.add_argument("--objective", required=True, choices=list(VALID_OBJECTIVES))
    parser.add_argument("--target_return", type=float, default=None)
    parser.add_argument("--target_volatility", type=float, default=None)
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
    available = [t for t in tickers if t in prices.columns and prices[t].dropna().shape[0] > 10]
    missing = [t for t in tickers if t not in available]
    if missing:
        sys.stderr.write(f"Warning: no data for {missing}, excluding.\n")
    if len(available) < 2:
        print(json.dumps({"error": "Fewer than 2 tickers have valid price data."}))
        sys.exit(1)

    prices = prices[available].dropna()
    tickers = available
    n = len(tickers)
    num_days = len(prices)

    mu, sigma = compute_stats(prices)

    # Handle max_return without target_volatility: default to 150% of min-var vol
    target_vol = args.target_volatility
    if args.objective == "max_return" and target_vol is None:
        # Compute min-variance portfolio vol as baseline
        res_mv = minimize(
            obj_min_variance,
            np.ones(n) / n,
            args=(sigma,),
            method="SLSQP",
            bounds=base_bounds(n, args.min_weight, args.max_weight),
            constraints=base_constraints(n),
            options={"ftol": 1e-12, "maxiter": 1000},
        )
        min_var_vol = float(np.sqrt(res_mv.x @ sigma @ res_mv.x))
        target_vol = min_var_vol * 1.5
        sys.stderr.write(
            f"No target_volatility provided for max_return; defaulting to "
            f"150% of min-variance vol = {target_vol:.4f}\n"
        )

    # Run optimisation
    try:
        opt_w, success, message, obj_val = run_optimisation(
            args.objective,
            mu,
            sigma,
            args.risk_free_rate,
            n,
            args.min_weight,
            args.max_weight,
            args.target_return,
            target_vol,
        )
    except Exception as exc:
        print(json.dumps({"error": f"Optimisation failed: {exc}"}))
        sys.exit(1)

    # Clip small negatives from numerical noise and renormalise
    opt_w = np.clip(opt_w, args.min_weight, args.max_weight)
    opt_w /= opt_w.sum()

    ret, vol, sharpe = portfolio_stats(opt_w, mu, sigma, args.risk_free_rate)
    rc = risk_contributions(opt_w, sigma)

    # Equal-weight baseline
    ew = np.ones(n) / n
    ew_ret, ew_vol, ew_sharpe = portfolio_stats(ew, mu, sigma, args.risk_free_rate)

    output = {
        "asset_names": tickers,
        "annual_returns": {t: round(float(r), 6) for t, r in zip(tickers, mu)},
        "annual_volatilities": {
            t: round(float(np.sqrt(sigma[i, i])), 6) for i, t in enumerate(tickers)
        },
        "optimal_weights": weights_to_dict(opt_w, tickers),
        "expected_return": round(ret, 6),
        "expected_volatility": round(vol, 6),
        "sharpe_ratio": round(sharpe, 6),
        "optimization_status": "success" if success else f"failed: {message}",
        "objective_value": round(obj_val, 8),
        "equal_weight_comparison": {
            "weights": weights_to_dict(ew, tickers),
            "expected_return": round(ew_ret, 6),
            "expected_volatility": round(ew_vol, 6),
            "sharpe_ratio": round(ew_sharpe, 6),
        },
        "risk_contributions": {t: round(float(r), 6) for t, r in zip(tickers, rc)},
        "metadata": {
            "start_date": args.start_date,
            "end_date": args.end_date,
            "num_trading_days": num_days,
            "objective": args.objective,
            "risk_free_rate": args.risk_free_rate,
            "target_return": args.target_return,
            "target_volatility": target_vol,
            "min_weight": args.min_weight,
            "max_weight": args.max_weight,
        },
    }

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
