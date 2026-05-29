#!/usr/bin/env python3
"""
run_factor_risk_allocation.py
-----------------------------
Decompose portfolio variance into Fama-French 5-factor systematic
components and idiosyncratic risk.

Usage:
    python run_factor_risk_allocation.py \
        --tickers AAPL MSFT GOOGL \
        --weights 0.4 0.35 0.25 \
        --start_date 2018-01-01 \
        --end_date 2023-12-31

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

warnings.filterwarnings("ignore")

FF5_DAILY_URL = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
    "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip"
)

FACTOR_COLS = ["Mkt-RF", "SMB", "HML", "RMW", "CMA"]


def download_ff5_monthly() -> pd.DataFrame:
    """Download FF 5-factor daily data and resample to monthly."""
    resp = requests.get(FF5_DAILY_URL, timeout=30)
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
        raise ValueError("Could not find header row in FF5 factor file.")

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

    # Compound to monthly
    def compound(s):
        return (1 + s).prod() - 1

    monthly = df.resample("ME").apply(compound)
    return monthly


def get_portfolio_returns(tickers, weights, start_date, end_date):
    """Download prices and compute monthly portfolio returns."""
    errors = []
    price_data = {}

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
            price_data[ticker] = close
        except Exception as e:
            errors.append(f"Failed to download {ticker}: {e}")

    if not price_data:
        raise ValueError("No price data could be retrieved.")

    prices = pd.DataFrame(price_data).dropna()
    daily_returns = prices.pct_change().dropna()

    available = list(price_data.keys())
    if len(available) != len(tickers):
        idx_map = {t: i for i, t in enumerate(tickers)}
        w = np.array([weights[idx_map[t]] for t in available], dtype=float)
        w /= w.sum()
    else:
        w = np.array(weights, dtype=float)

    port_daily = daily_returns[available].dot(w)
    port_monthly = (1 + port_daily).resample("ME").prod() - 1

    return port_monthly, errors


def decompose_variance(port_returns: pd.Series, ff_monthly: pd.DataFrame):
    """Run 5-factor regression and decompose variance."""
    merged = pd.DataFrame({"port_ret": port_returns}).join(ff_monthly, how="inner").dropna()

    merged["excess_ret"] = merged["port_ret"] - merged["RF"]

    y = merged["excess_ret"]
    X = sm.add_constant(merged[FACTOR_COLS])

    nw_lags = max(1, int(len(y) ** 0.25))
    fit = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": nw_lags})

    betas = np.array([fit.params[f] for f in FACTOR_COLS])

    # Factor covariance matrix from historical data
    factor_data = merged[FACTOR_COLS].values
    sigma_f = np.cov(factor_data, rowvar=False)  # 5×5

    # Systematic variance = β' Σ_F β
    systematic_var = float(betas @ sigma_f @ betas)

    # Total portfolio variance (monthly)
    total_var_monthly = float(merged["port_ret"].var())
    total_var_ann = total_var_monthly * 12
    systematic_var_ann = systematic_var * 12

    # Idiosyncratic variance = residual variance
    resid_var_monthly = float(fit.resid.var())
    resid_var_ann = resid_var_monthly * 12

    # Per-factor marginal variance contribution
    # For each factor i: contribution = β_i * (Σ_F β)_i
    sigma_f_beta = sigma_f @ betas  # vector of length 5
    per_factor_var_monthly = betas * sigma_f_beta  # element-wise

    # Normalise to sum to systematic_var (handles rounding)
    if systematic_var != 0:
        per_factor_var_monthly = per_factor_var_monthly * (systematic_var / per_factor_var_monthly.sum())

    per_factor_var_ann = per_factor_var_monthly * 12

    factor_contributions = {}
    for i, f in enumerate(FACTOR_COLS):
        vc = float(per_factor_var_ann[i])
        factor_contributions[f] = {
            "variance_contribution": round(vc, 8),
            "pct_of_total": round(100.0 * vc / total_var_ann, 4) if total_var_ann > 0 else 0.0,
        }

    factor_contributions["Residual"] = {
        "variance_contribution": round(resid_var_ann, 8),
        "pct_of_total": round(100.0 * resid_var_ann / total_var_ann, 4) if total_var_ann > 0 else 0.0,
    }

    systematic_pct = round(100.0 * systematic_var_ann / total_var_ann, 4) if total_var_ann > 0 else 0.0
    idio_pct = round(100.0 * resid_var_ann / total_var_ann, 4) if total_var_ann > 0 else 0.0

    return {
        "factor_variance_contributions": factor_contributions,
        "systematic_variance_pct": systematic_pct,
        "idiosyncratic_variance_pct": idio_pct,
        "total_portfolio_variance": round(total_var_ann, 8),
        "total_portfolio_volatility": round(float(np.sqrt(total_var_ann)), 6),
        "r_squared_5factor": round(float(fit.rsquared), 6),
        "factor_betas": {f: round(float(fit.params[f]), 6) for f in FACTOR_COLS},
        "observations": int(len(merged)),
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Factor Risk Allocation")
    parser.add_argument("--tickers", nargs="+", required=True)
    parser.add_argument("--weights", nargs="+", type=float, default=None)
    parser.add_argument("--start_date", required=True)
    parser.add_argument("--end_date", default=None)
    return parser.parse_args()


def main():
    args = parse_args()

    tickers = args.tickers
    weights = args.weights if args.weights else [1.0 / len(tickers)] * len(tickers)
    start_date = args.start_date
    end_date = args.end_date or date.today().isoformat()

    if len(weights) != len(tickers):
        print(json.dumps({"error": "weights length must equal tickers length."}))
        sys.exit(1)

    w_sum = sum(weights)
    if abs(w_sum - 1.0) > 0.001:
        weights = [w / w_sum for w in weights]

    all_errors = []

    try:
        port_returns, port_errors = get_portfolio_returns(tickers, weights, start_date, end_date)
        all_errors.extend(port_errors)
    except Exception as e:
        print(json.dumps({"error": f"Portfolio return computation failed: {e}"}))
        sys.exit(1)

    try:
        ff_monthly = download_ff5_monthly()
    except Exception as e:
        print(json.dumps({"error": f"Failed to download FF5 factors: {e}"}))
        sys.exit(1)

    try:
        result = decompose_variance(port_returns, ff_monthly)
    except Exception as e:
        print(json.dumps({"error": f"Variance decomposition failed: {e}"}))
        sys.exit(1)

    if result["observations"] < 24:
        all_errors.append(
            f"Only {result['observations']} observations; results may be unreliable. "
            "Recommend at least 24 months."
        )

    result["errors"] = all_errors
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
