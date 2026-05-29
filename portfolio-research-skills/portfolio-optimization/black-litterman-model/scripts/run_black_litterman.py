#!/usr/bin/env python3
"""
run_black_litterman.py
Full Black-Litterman implementation with absolute views.
Prints a JSON object to stdout.

Usage:
    python run_black_litterman.py \
        --tickers "AAPL,MSFT,JPM,JNJ" \
        --start_date "2020-01-01" \
        --end_date "2024-12-31" \
        --market_weights '{"AAPL": 0.30, "MSFT": 0.30, "JPM": 0.20, "JNJ": 0.20}' \
        --views '{"AAPL": 0.18, "MSFT": 0.14}' \
        --view_confidence '{"AAPL": 0.65, "MSFT": 0.80}' \
        --tau 0.05 \
        --risk_free_rate 0.045

BL Formula (absolute views):
    pi       = lambda * Sigma * w_mkt      (equilibrium returns)
    M        = tau * Sigma                 (prior uncertainty)
    Omega    = diag(... tau * p_i Sigma p_i / confidence_i ...)
    mu_BL    = [M^-1 + P'*Omega^-1*P]^-1 * [M^-1 * pi + P'*Omega^-1*Q]
    Sigma_BL = Sigma + [M^-1 + P'*Omega^-1*P]^-1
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
# Covariance estimation
# ---------------------------------------------------------------------------

def compute_covariance(prices: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
    """Return (annualised mean returns, annualised covariance matrix)."""
    daily = prices.pct_change().dropna()
    mu = daily.mean().values * 252
    sigma = daily.cov().values * 252
    return mu, sigma


# ---------------------------------------------------------------------------
# Black-Litterman core
# ---------------------------------------------------------------------------

def compute_lambda(
    market_weights: np.ndarray,
    sigma: np.ndarray,
    risk_free_rate: float,
    market_return: float = 0.10,
) -> float:
    """
    Estimate risk aversion lambda via CAPM:
        lambda = (E[R_mkt] - rf) / (w_mkt' * Sigma * w_mkt)
    Uses historical market portfolio return as E[R_mkt].
    """
    port_var = float(market_weights @ sigma @ market_weights)
    if port_var < 1e-12:
        return 2.5
    return (market_return - risk_free_rate) / port_var


def black_litterman(
    sigma: np.ndarray,
    market_weights: np.ndarray,
    views: Dict[str, float],
    view_confidence: Dict[str, float],
    tickers: List[str],
    tau: float,
    risk_free_rate: float,
    market_return: float,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Compute BL posterior mean and covariance.

    Returns:
        pi          : n-vector equilibrium returns
        mu_bl       : n-vector posterior expected returns
        sigma_bl    : n×n posterior covariance
    """
    n = len(tickers)
    ticker_idx = {t: i for i, t in enumerate(tickers)}

    # Implied equilibrium returns: pi = lambda * Sigma * w_mkt
    lam = compute_lambda(market_weights, sigma, risk_free_rate, market_return)
    pi = lam * sigma @ market_weights  # shape (n,)

    # If no views, return prior unchanged
    if not views:
        return pi, pi.copy(), sigma.copy()

    view_tickers = [t for t in views if t in ticker_idx]
    k = len(view_tickers)

    # P matrix: k×n pick matrix (absolute views → single 1 per row)
    P = np.zeros((k, n))
    Q = np.zeros(k)
    omega_diag = np.zeros(k)

    for i, ticker in enumerate(view_tickers):
        j = ticker_idx[ticker]
        P[i, j] = 1.0
        Q[i] = views[ticker]
        conf = view_confidence.get(ticker, 0.5)
        conf = max(1e-6, min(1.0 - 1e-6, conf))
        # Omega_ii = tau * p_i' * Sigma * p_i / confidence
        # Higher confidence → lower uncertainty → smaller Omega
        p_i = P[i]
        omega_diag[i] = tau * float(p_i @ sigma @ p_i) / conf

    Omega = np.diag(omega_diag)
    M = tau * sigma  # prior uncertainty

    # Posterior mean:
    # mu_BL = [M^-1 + P'*Omega^-1*P]^-1 * [M^-1 * pi + P'*Omega^-1*Q]
    try:
        M_inv = np.linalg.inv(M + 1e-8 * np.eye(n))
    except np.linalg.LinAlgError:
        M_inv = np.linalg.pinv(M)

    try:
        Omega_inv = np.linalg.inv(Omega + 1e-12 * np.eye(k))
    except np.linalg.LinAlgError:
        Omega_inv = np.linalg.pinv(Omega)

    A = M_inv + P.T @ Omega_inv @ P  # n×n
    b = M_inv @ pi + P.T @ Omega_inv @ Q  # n-vector

    try:
        A_inv = np.linalg.inv(A + 1e-8 * np.eye(n))
    except np.linalg.LinAlgError:
        A_inv = np.linalg.pinv(A)

    mu_bl = A_inv @ b

    # Posterior covariance: Sigma_BL = Sigma + A^-1
    sigma_bl = sigma + A_inv

    # Ensure positive semi-definiteness (regularise if needed)
    eigvals = np.linalg.eigvalsh(sigma_bl)
    if eigvals.min() < 0:
        sigma_bl += (-eigvals.min() + 1e-8) * np.eye(n)

    return pi, mu_bl, sigma_bl


# ---------------------------------------------------------------------------
# BL optimal weights (mean-variance under posterior)
# ---------------------------------------------------------------------------

def bl_optimal_weights(
    mu_bl: np.ndarray,
    sigma_bl: np.ndarray,
    risk_free_rate: float,
    tickers: List[str],
    min_weight: float = 0.0,
    max_weight: float = 1.0,
) -> np.ndarray:
    """Compute mean-variance optimal weights under BL posterior (max Sharpe, long-only)."""
    n = len(tickers)
    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]
    bounds = [(min_weight, max_weight)] * n

    def neg_sharpe(w):
        ret = float(w @ mu_bl)
        vol = float(np.sqrt(w @ sigma_bl @ w))
        return -(ret - risk_free_rate) / (vol + 1e-12)

    best = None
    rng = np.random.default_rng(42)
    for _ in range(5):
        x0 = rng.dirichlet(np.ones(n))
        res = minimize(
            neg_sharpe,
            x0,
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options={"ftol": 1e-12, "maxiter": 1000},
        )
        if best is None or (res.success and res.fun < best.fun):
            best = res

    if best is None or not best.success:
        return np.ones(n) / n

    w = np.clip(best.x, min_weight, max_weight)
    w /= w.sum()
    return w


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def dict_to_matrix(d: Dict[str, Dict[str, float]], tickers: List[str]) -> Dict[str, Dict[str, float]]:
    return {t1: {t2: round(float(d[i, j]), 6) for j, t2 in enumerate(tickers)}
            for i, t1 in enumerate(tickers)}


def matrix_to_nested(mat: np.ndarray, tickers: List[str]) -> Dict[str, Dict[str, float]]:
    return {t1: {t2: round(float(mat[i, j]), 6) for j, t2 in enumerate(tickers)}
            for i, t1 in enumerate(tickers)}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Black-Litterman model")
    parser.add_argument("--tickers", required=True)
    parser.add_argument("--start_date", required=True)
    parser.add_argument("--end_date", required=True)
    parser.add_argument("--market_weights", type=str, default=None,
                        help="JSON dict of ticker→weight, e.g. '{\"AAPL\": 0.5}'")
    parser.add_argument("--views", type=str, default="{}",
                        help="JSON dict of ticker→expected_return")
    parser.add_argument("--view_confidence", type=str, default="{}",
                        help="JSON dict of ticker→confidence [0,1]")
    parser.add_argument("--tau", type=float, default=0.05)
    parser.add_argument("--risk_free_rate", type=float, default=0.045)
    parser.add_argument("--morningstar_views_used", type=str, default="[]",
                        help="JSON list of tickers whose views came from Morningstar FV")
    args = parser.parse_args()

    tickers = [t.strip().upper() for t in args.tickers.split(",") if t.strip()]
    if len(tickers) < 2:
        print(json.dumps({"error": "At least 2 tickers are required."}))
        sys.exit(1)

    # Parse JSON arguments
    try:
        views_raw: Dict[str, float] = json.loads(args.views) if args.views else {}
    except json.JSONDecodeError as e:
        print(json.dumps({"error": f"Invalid --views JSON: {e}"}))
        sys.exit(1)

    try:
        view_confidence_raw: Dict[str, float] = (
            json.loads(args.view_confidence) if args.view_confidence else {}
        )
    except json.JSONDecodeError as e:
        print(json.dumps({"error": f"Invalid --view_confidence JSON: {e}"}))
        sys.exit(1)

    try:
        ms_views_used: List[str] = (
            json.loads(args.morningstar_views_used) if args.morningstar_views_used else []
        )
    except json.JSONDecodeError:
        ms_views_used = []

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

    mu_hist, sigma = compute_covariance(prices)

    # Market weights
    if args.market_weights:
        try:
            mw_raw = json.loads(args.market_weights)
        except json.JSONDecodeError as e:
            print(json.dumps({"error": f"Invalid --market_weights JSON: {e}"}))
            sys.exit(1)
        mw_arr = np.array([mw_raw.get(t, 0.0) for t in tickers], dtype=float)
        if mw_arr.sum() < 1e-10:
            mw_arr = np.ones(n) / n
        else:
            mw_arr /= mw_arr.sum()
    else:
        mw_arr = np.ones(n) / n

    # Filter views to available tickers
    views = {t: v for t, v in views_raw.items() if t in tickers}
    view_confidence = {t: c for t, c in view_confidence_raw.items() if t in tickers}

    # Estimate market return from historical market portfolio
    market_return_hist = float(np.dot(mw_arr, mu_hist))

    # Run Black-Litterman
    pi, mu_bl, sigma_bl = black_litterman(
        sigma=sigma,
        market_weights=mw_arr,
        views=views,
        view_confidence=view_confidence,
        tickers=tickers,
        tau=args.tau,
        risk_free_rate=args.risk_free_rate,
        market_return=market_return_hist,
    )

    # BL optimal weights
    bl_weights = bl_optimal_weights(mu_bl, sigma_bl, args.risk_free_rate, tickers)

    # Assemble views_used for output
    views_used_out: Dict[str, Any] = {}
    for t, v in views.items():
        source = "morningstar_fair_value" if t in ms_views_used else "user_supplied"
        views_used_out[t] = {
            "view_return": round(float(v), 6),
            "confidence": round(float(view_confidence.get(t, 0.5)), 4),
            "source": source,
        }

    # Lambda
    lam = compute_lambda(mw_arr, sigma, args.risk_free_rate, market_return_hist)

    output = {
        "asset_names": tickers,
        "equilibrium_returns": {t: round(float(pi[i]), 6) for i, t in enumerate(tickers)},
        "posterior_returns": {t: round(float(mu_bl[i]), 6) for i, t in enumerate(tickers)},
        "views_used": views_used_out,
        "posterior_covariance": matrix_to_nested(sigma_bl, tickers),
        "bl_optimal_weights": {t: round(float(bl_weights[i]), 6) for i, t in enumerate(tickers)},
        "market_weights_used": {t: round(float(mw_arr[i]), 6) for i, t in enumerate(tickers)},
        "weight_changes_from_market": {
            t: round(float(bl_weights[i] - mw_arr[i]), 6) for i, t in enumerate(tickers)
        },
        "morningstar_views_used": [t for t in ms_views_used if t in tickers],
        "metadata": {
            "start_date": args.start_date,
            "end_date": args.end_date,
            "num_trading_days": num_days,
            "tau": args.tau,
            "risk_free_rate": args.risk_free_rate,
            "num_views": len(views),
            "lambda_risk_aversion": round(lam, 4),
        },
    }

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
