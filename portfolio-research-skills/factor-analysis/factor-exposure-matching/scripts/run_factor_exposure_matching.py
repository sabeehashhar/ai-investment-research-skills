#!/usr/bin/env python3
"""
run_factor_exposure_matching.py
-------------------------------
Find a combination of candidate instruments whose Fama-French factor
loadings most closely replicate those of a target portfolio.

Usage:
    python run_factor_exposure_matching.py \
        --target_tickers AAPL MSFT GOOGL \
        --target_weights 0.4 0.35 0.25 \
        --candidate_tickers SPY IWM VTV QQQ VUG VBR \
        --start_date 2018-01-01 \
        --end_date 2023-12-31 \
        --max_candidates 10

Prints a single JSON object to stdout.
"""

import argparse
import io
import json
import sys
import warnings
import zipfile
from datetime import date

import numpy as np
import pandas as pd
import requests
import yfinance as yf
import statsmodels.api as sm
from scipy.optimize import minimize

warnings.filterwarnings("ignore")

FF3_DAILY_URL = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
    "F-F_Research_Data_Factors_daily_CSV.zip"
)

FACTOR_COLS = ["Mkt-RF", "SMB", "HML"]


def download_ff3_monthly() -> pd.DataFrame:
    """Download FF 3-factor daily data and resample to monthly."""
    resp = requests.get(FF3_DAILY_URL, timeout=30)
    resp.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        name = [n for n in zf.namelist() if n.lower().endswith(".csv")][0]
        raw = zf.read(name).decode("utf-8", errors="replace")

    lines = raw.splitlines()
    header_idx = None
    for i, line in enumerate(lines):
        if "Mkt-RF" in line or "Mkt_RF" in line:
            header_idx = i
            break
    if header_idx is None:
        raise ValueError("Could not find header row in FF3 factor file.")

    data_lines = lines[header_idx:]
    end_idx = len(data_lines)
    for i, line in enumerate(data_lines[1:], 1):
        stripped = line.strip()
        if stripped and not stripped[0].isdigit() and stripped[0] != "-":
            end_idx = i
            break

    csv_block = "\n".join(data_lines[:end_idx])
    df = pd.read_csv(io.StringIO(csv_block), skipinitialspace=True)
    df.columns = [c.strip().replace(" ", "_") for c in df.columns]
    date_col = df.columns[0]
    df = df.rename(columns={date_col: "Date"})
    df["Date"] = df["Date"].astype(str).str.strip()

    def parse_date(s):
        s = str(s).strip()
        if len(s) == 8:
            return pd.to_datetime(s, format="%Y%m%d", errors="coerce")
        return pd.to_datetime(s, errors="coerce")

    df["Date"] = df["Date"].apply(parse_date)
    df = df.dropna(subset=["Date"]).set_index("Date").sort_index()

    all_cols = FACTOR_COLS + ["RF"]
    for col in all_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce") / 100.0

    df = df[all_cols].dropna()

    def compound(s):
        return (1 + s).prod() - 1

    return df.resample("ME").apply(compound)


def get_returns_for_tickers(tickers, start_date, end_date):
    """Download price data and compute monthly returns. Returns dict of {ticker: series}."""
    results = {}
    errors = []

    for ticker in tickers:
        try:
            hist = yf.download(ticker, start=start_date, end=end_date, progress=False, auto_adjust=True)
            if hist.empty:
                errors.append(f"No data for {ticker}; excluding.")
                continue
            if isinstance(hist.columns, pd.MultiIndex):
                close = hist["Close"][ticker] if ticker in hist["Close"].columns else hist["Close"].iloc[:, 0]
            else:
                close = hist["Close"]
            daily = close.pct_change().dropna()
            monthly = (1 + daily).resample("ME").prod() - 1
            results[ticker] = monthly
        except Exception as e:
            errors.append(f"Failed to download {ticker}: {e}")

    return results, errors


def compute_factor_loadings(return_series: pd.Series, ff_monthly: pd.DataFrame) -> dict:
    """Run OLS regression to compute FF factor loadings for a return series."""
    merged = pd.DataFrame({"ret": return_series}).join(ff_monthly, how="inner").dropna()
    if len(merged) < 12:
        return None

    merged["excess_ret"] = merged["ret"] - merged["RF"]
    y = merged["excess_ret"]
    X = sm.add_constant(merged[FACTOR_COLS])
    fit = sm.OLS(y, X).fit()
    return {f: float(fit.params[f]) for f in FACTOR_COLS}


def compute_portfolio_returns(ticker_returns: dict, tickers: list, weights: list) -> pd.Series:
    """Compute weighted portfolio return series."""
    available = [t for t in tickers if t in ticker_returns]
    if not available:
        raise ValueError("No returns available for portfolio tickers.")

    idx_map = {t: i for i, t in enumerate(tickers)}
    w = np.array([weights[idx_map[t]] for t in available], dtype=float)
    w /= w.sum()

    df = pd.DataFrame({t: ticker_returns[t] for t in available}).dropna()
    return df.dot(w)


def optimise_matching(
    target_loadings: dict,
    candidate_loadings: dict,
    max_candidates: int,
) -> tuple:
    """
    Find candidate weights minimising sum of squared factor loading differences.
    Returns (weights_dict, converged).
    """
    candidates = list(candidate_loadings.keys())
    n = len(candidates)

    target_vec = np.array([target_loadings[f] for f in FACTOR_COLS])
    # Matrix of candidate loadings: shape (n_factors, n_candidates)
    cand_matrix = np.array([[candidate_loadings[c][f] for c in candidates] for f in FACTOR_COLS])

    def objective(w):
        matched_loadings = cand_matrix @ w
        diff = matched_loadings - target_vec
        return float(diff @ diff)

    def gradient(w):
        matched_loadings = cand_matrix @ w
        diff = matched_loadings - target_vec
        return 2.0 * (cand_matrix.T @ diff)

    constraints = [{"type": "eq", "fun": lambda w: w.sum() - 1.0}]
    bounds = [(0.0, 1.0)] * n

    x0 = np.ones(n) / n
    result = minimize(
        objective,
        x0,
        jac=gradient,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={"maxiter": 1000, "ftol": 1e-10},
    )

    converged = bool(result.success)
    weights = result.x

    # Zero out tiny weights below threshold
    threshold = 1e-4
    weights[weights < threshold] = 0.0
    if weights.sum() > 0:
        weights /= weights.sum()

    # Enforce max_candidates: keep top-N by weight and re-optimise
    if np.count_nonzero(weights) > max_candidates:
        top_idx = np.argsort(weights)[-max_candidates:]
        mask = np.zeros(n, dtype=bool)
        mask[top_idx] = True
        bounded_bounds = [(0.0, 1.0) if mask[i] else (0.0, 0.0) for i in range(n)]
        result2 = minimize(
            objective,
            weights * mask,
            jac=gradient,
            method="SLSQP",
            bounds=bounded_bounds,
            constraints=constraints,
            options={"maxiter": 1000, "ftol": 1e-10},
        )
        converged = bool(result2.success)
        weights = result2.x
        weights[weights < threshold] = 0.0
        if weights.sum() > 0:
            weights /= weights.sum()

    weights_dict = {candidates[i]: round(float(weights[i]), 6) for i in range(n) if weights[i] > 0.0}
    return weights_dict, converged


def parse_args():
    parser = argparse.ArgumentParser(description="Factor Exposure Matching")
    parser.add_argument("--target_tickers", nargs="+", required=True)
    parser.add_argument("--target_weights", nargs="+", type=float, default=None)
    parser.add_argument("--candidate_tickers", nargs="+", required=True)
    parser.add_argument("--start_date", required=True)
    parser.add_argument("--end_date", default=None)
    parser.add_argument("--max_candidates", type=int, default=10)
    return parser.parse_args()


def main():
    args = parse_args()

    target_tickers = args.target_tickers
    target_weights = args.target_weights or [1.0 / len(target_tickers)] * len(target_tickers)
    candidate_tickers = args.candidate_tickers
    start_date = args.start_date
    end_date = args.end_date or date.today().isoformat()
    max_candidates = args.max_candidates

    if len(target_weights) != len(target_tickers):
        print(json.dumps({"error": "target_weights length must equal target_tickers length."}))
        sys.exit(1)

    w_sum = sum(target_weights)
    if abs(w_sum - 1.0) > 0.001:
        target_weights = [w / w_sum for w in target_weights]

    all_errors = []

    # Download returns for all tickers
    all_tickers = list(set(target_tickers + candidate_tickers))
    all_returns, download_errors = get_returns_for_tickers(all_tickers, start_date, end_date)
    all_errors.extend(download_errors)

    # Download FF factors
    try:
        ff_monthly = download_ff3_monthly()
    except Exception as e:
        print(json.dumps({"error": f"Failed to download FF3 factors: {e}"}))
        sys.exit(1)

    # Compute target portfolio returns
    try:
        target_returns = compute_portfolio_returns(all_returns, target_tickers, target_weights)
    except Exception as e:
        print(json.dumps({"error": f"Failed to compute target portfolio returns: {e}"}))
        sys.exit(1)

    # Compute target factor loadings
    target_loadings = compute_factor_loadings(target_returns, ff_monthly)
    if target_loadings is None:
        print(json.dumps({"error": "Insufficient data for target portfolio factor regression."}))
        sys.exit(1)

    # Compute candidate factor loadings
    candidate_loadings = {}
    for ticker in candidate_tickers:
        if ticker not in all_returns:
            continue
        loadings = compute_factor_loadings(all_returns[ticker], ff_monthly)
        if loadings is not None:
            candidate_loadings[ticker] = loadings
        else:
            all_errors.append(f"Insufficient data for candidate {ticker}; excluding.")

    if len(candidate_loadings) < 3:
        print(json.dumps({"error": "Fewer than 3 candidates have sufficient data. Provide a broader universe."}))
        sys.exit(1)

    # Optimise matching
    try:
        matched_weights, converged = optimise_matching(target_loadings, candidate_loadings, max_candidates)
    except Exception as e:
        print(json.dumps({"error": f"Optimisation failed: {e}"}))
        sys.exit(1)

    # Compute matched portfolio factor loadings
    matched_loadings = {f: 0.0 for f in FACTOR_COLS}
    for ticker, w in matched_weights.items():
        for f in FACTOR_COLS:
            matched_loadings[f] += w * candidate_loadings[ticker][f]

    factor_diffs = {f: round(abs(matched_loadings[f] - target_loadings[f]), 6) for f in FACTOR_COLS}
    matched_loadings = {f: round(matched_loadings[f], 6) for f in FACTOR_COLS}
    target_loadings_out = {f: round(target_loadings[f], 6) for f in FACTOR_COLS}

    # Compute tracking error vs target
    matched_cands = list(matched_weights.keys())
    matched_w_arr = np.array([matched_weights[t] for t in matched_cands])
    cand_df = pd.DataFrame({t: all_returns[t] for t in matched_cands if t in all_returns}).dropna()

    if not cand_df.empty:
        matched_port_returns = cand_df.dot(matched_w_arr[:len(matched_cands)])
        combined = pd.DataFrame({
            "target": target_returns,
            "matched": matched_port_returns,
        }).dropna()

        if len(combined) > 1:
            tracking_diff = combined["matched"] - combined["target"]
            tracking_error_ann = float(tracking_diff.std() * np.sqrt(12))

            # R² of matched vs target
            y = combined["target"]
            X = sm.add_constant(combined["matched"])
            r2_fit = sm.OLS(y, X).fit()
            r_squared_vs_target = float(r2_fit.rsquared)
            n_obs = int(len(combined))
        else:
            tracking_error_ann = None
            r_squared_vs_target = None
            n_obs = 0
    else:
        tracking_error_ann = None
        r_squared_vs_target = None
        n_obs = 0

    if n_obs < 24:
        all_errors.append(
            f"Only {n_obs} overlapping observations; results may be unreliable. "
            "Recommend at least 24 months."
        )

    output = {
        "matched_weights": matched_weights,
        "target_factor_loadings": target_loadings_out,
        "matched_factor_loadings": matched_loadings,
        "factor_loading_differences": factor_diffs,
        "tracking_error_annualised": round(tracking_error_ann, 6) if tracking_error_ann is not None else None,
        "r_squared_vs_target": round(r_squared_vs_target, 6) if r_squared_vs_target is not None else None,
        "n_candidates_used": len(matched_weights),
        "optimiser_converged": converged,
        "observations": n_obs,
        "errors": all_errors,
    }

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
