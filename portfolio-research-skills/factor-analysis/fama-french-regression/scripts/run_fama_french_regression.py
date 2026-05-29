#!/usr/bin/env python3
"""
run_fama_french_regression.py
-----------------------------
Fama-French factor regression for a portfolio or single ticker.

Usage:
    python run_fama_french_regression.py \
        --tickers AAPL MSFT \
        --weights 0.6 0.4 \
        --start_date 2018-01-01 \
        --end_date 2023-12-31 \
        --model 3factor \
        --frequency monthly

Prints a single JSON object to stdout.
"""

import argparse
import io
import json
import sys
import warnings
import zipfile
from datetime import datetime, date

import numpy as np
import pandas as pd
import requests
import yfinance as yf
import statsmodels.api as sm

warnings.filterwarnings("ignore")

# ── Kenneth French Data Library URLs ─────────────────────────────────────────
FF3_DAILY_URL = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
    "F-F_Research_Data_Factors_daily_CSV.zip"
)
FF5_DAILY_URL = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
    "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip"
)
MOM_DAILY_URL = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
    "F-F_Momentum_Factor_daily_CSV.zip"
)


def download_ff_factors(model: str, frequency: str) -> pd.DataFrame:
    """Download and parse Fama-French factor data."""
    errors = []

    def fetch_csv_from_zip(url: str) -> pd.DataFrame:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
            name = [n for n in zf.namelist() if n.endswith(".CSV") or n.endswith(".csv")][0]
            raw = zf.read(name).decode("utf-8", errors="replace")
        # Find header row — skip description lines before the data
        lines = raw.splitlines()
        header_idx = None
        for i, line in enumerate(lines):
            if "Mkt-RF" in line or "Mkt_RF" in line:
                header_idx = i
                break
        if header_idx is None:
            raise ValueError(f"Could not find header row in {url}")
        data_lines = lines[header_idx:]
        # Find end of data (blank line or "Annual" section marker)
        end_idx = len(data_lines)
        for i, line in enumerate(data_lines[1:], 1):
            stripped = line.strip()
            if stripped == "" or (stripped and not stripped[0].isdigit() and stripped[0] != "-"):
                # Check if next meaningful line still looks like a data row
                if stripped and not stripped[0].isdigit():
                    end_idx = i
                    break
        csv_block = "\n".join(data_lines[:end_idx])
        df = pd.read_csv(io.StringIO(csv_block), skipinitialspace=True)
        df.columns = [c.strip().replace(" ", "_") for c in df.columns]
        # Rename date column
        date_col = df.columns[0]
        df = df.rename(columns={date_col: "Date"})
        df["Date"] = df["Date"].astype(str).str.strip()
        return df

    # Fetch 3-factor or 5-factor base
    if model in ("3factor", "6factor"):
        base_df = fetch_csv_from_zip(FF3_DAILY_URL)
        base_df = base_df[["Date", "Mkt-RF", "SMB", "HML", "RF"]].copy()
    else:  # 5factor or 6factor with 5-factor base
        base_df = fetch_csv_from_zip(FF5_DAILY_URL)
        base_df = base_df[["Date", "Mkt-RF", "SMB", "HML", "RMW", "CMA", "RF"]].copy()

    if model == "6factor":
        mom_df = fetch_csv_from_zip(MOM_DAILY_URL)
        mom_col = [c for c in mom_df.columns if c not in ("Date", "RF")][0]
        mom_df = mom_df[["Date", mom_col]].rename(columns={mom_col: "Mom"})
        base_df = base_df.merge(mom_df, on="Date", how="inner")

    # Parse dates — daily format is YYYYMMDD
    def parse_date(s):
        s = str(s).strip()
        if len(s) == 8:
            return pd.to_datetime(s, format="%Y%m%d", errors="coerce")
        return pd.to_datetime(s, errors="coerce")

    base_df["Date"] = base_df["Date"].apply(parse_date)
    base_df = base_df.dropna(subset=["Date"])
    base_df = base_df.set_index("Date").sort_index()

    # Convert from percentage to decimal
    numeric_cols = [c for c in base_df.columns]
    for col in numeric_cols:
        base_df[col] = pd.to_numeric(base_df[col], errors="coerce") / 100.0

    base_df = base_df.dropna()

    if frequency == "monthly":
        # Resample to month-end: compound daily returns
        def compound(series):
            return (1 + series).prod() - 1

        base_df = base_df.resample("ME").apply(compound)

    return base_df


def get_portfolio_returns(
    tickers: list,
    weights: list,
    start_date: str,
    end_date: str,
    frequency: str,
) -> tuple:
    """Download price history and compute portfolio returns."""
    errors = []
    price_data = {}

    for ticker in tickers:
        try:
            hist = yf.download(ticker, start=start_date, end=end_date, progress=False, auto_adjust=True)
            if hist.empty:
                errors.append(f"No data returned for ticker {ticker}; excluding from portfolio.")
                continue
            # Handle MultiIndex columns from yfinance
            if isinstance(hist.columns, pd.MultiIndex):
                close = hist["Close"][ticker] if ticker in hist["Close"].columns else hist["Close"].iloc[:, 0]
            else:
                close = hist["Close"]
            price_data[ticker] = close
        except Exception as e:
            errors.append(f"Failed to download {ticker}: {e}")

    if not price_data:
        raise ValueError("No price data could be retrieved for any ticker.")

    prices = pd.DataFrame(price_data).dropna()
    daily_returns = prices.pct_change().dropna()

    # Reconcile weights with available tickers
    available_tickers = list(price_data.keys())
    if len(available_tickers) != len(tickers):
        idx_map = {t: i for i, t in enumerate(tickers)}
        w_array = np.array([weights[idx_map[t]] for t in available_tickers], dtype=float)
        w_array = w_array / w_array.sum()
    else:
        w_array = np.array(weights, dtype=float)

    portfolio_daily = daily_returns[available_tickers].dot(w_array)

    if frequency == "monthly":
        portfolio_returns = (1 + portfolio_daily).resample("ME").prod() - 1
    else:
        portfolio_returns = portfolio_daily

    return portfolio_returns, errors


def run_regression(
    portfolio_returns: pd.Series,
    ff_factors: pd.DataFrame,
    model: str,
    frequency: str,
) -> dict:
    """Run OLS regression with Newey-West HAC standard errors."""
    # Compute excess portfolio return
    merged = pd.DataFrame({"port_ret": portfolio_returns}).join(ff_factors, how="inner")
    merged = merged.dropna()

    if len(merged) < 12:
        raise ValueError(f"Insufficient observations after merging: {len(merged)}. Need at least 12.")

    merged["excess_ret"] = merged["port_ret"] - merged["RF"]

    factor_cols = ["Mkt-RF", "SMB", "HML"]
    if model in ("5factor", "6factor"):
        factor_cols += ["RMW", "CMA"]
    if model == "6factor":
        factor_cols.append("Mom")

    y = merged["excess_ret"]
    X = sm.add_constant(merged[factor_cols])

    # Newey-West lags: roughly T^(1/4)
    nw_lags = max(1, int(len(y) ** 0.25))
    model_fit = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": nw_lags})

    # Annualisation factor
    ann_factor = 12 if frequency == "monthly" else 252

    alpha_period = model_fit.params["const"]
    alpha_ann = (1 + alpha_period) ** ann_factor - 1

    factor_loadings = {}
    for f in factor_cols:
        factor_loadings[f] = {
            "beta": round(float(model_fit.params[f]), 6),
            "tstat": round(float(model_fit.tvalues[f]), 4),
            "pvalue": round(float(model_fit.pvalues[f]), 6),
        }

    residuals = model_fit.resid
    resid_vol_period = float(residuals.std())
    resid_vol_ann = resid_vol_period * np.sqrt(ann_factor)

    ir = alpha_ann / resid_vol_ann if resid_vol_ann > 0 else 0.0

    return {
        "alpha_annualised": round(alpha_ann, 6),
        "alpha_tstat": round(float(model_fit.tvalues["const"]), 4),
        "alpha_pvalue": round(float(model_fit.pvalues["const"]), 6),
        "factor_loadings": factor_loadings,
        "r_squared": round(float(model_fit.rsquared), 6),
        "adj_r_squared": round(float(model_fit.rsquared_adj), 6),
        "information_ratio": round(ir, 4),
        "residual_volatility": round(resid_vol_ann, 6),
        "observations": int(len(merged)),
        "merged_data": merged,  # passed through for rolling betas
        "factor_cols": factor_cols,
        "ann_factor": ann_factor,
    }


def compute_rolling_betas(
    merged: pd.DataFrame,
    factor_cols: list,
    window: int = 12,
) -> dict:
    """Compute rolling OLS betas with a fixed window."""
    rolling_betas = {}

    for i in range(window, len(merged) + 1):
        subset = merged.iloc[i - window: i]
        y = subset["excess_ret"]
        X = sm.add_constant(subset[factor_cols])
        try:
            fit = sm.OLS(y, X).fit()
            date_key = merged.index[i - 1].strftime("%Y-%m-%d")
            rolling_betas[date_key] = {
                f: round(float(fit.params[f]), 6) for f in factor_cols
            }
        except Exception:
            continue

    return rolling_betas


def parse_args():
    parser = argparse.ArgumentParser(description="Fama-French Factor Regression")
    parser.add_argument("--tickers", nargs="+", required=True)
    parser.add_argument("--weights", nargs="+", type=float, default=None)
    parser.add_argument("--start_date", required=True)
    parser.add_argument("--end_date", default=None)
    parser.add_argument("--model", default="3factor", choices=["3factor", "5factor", "6factor"])
    parser.add_argument("--frequency", default="monthly", choices=["daily", "monthly"])
    return parser.parse_args()


def main():
    args = parse_args()

    tickers = args.tickers
    weights = args.weights if args.weights else [1.0 / len(tickers)] * len(tickers)
    start_date = args.start_date
    end_date = args.end_date or date.today().isoformat()
    model = args.model
    frequency = args.frequency

    # Validate weights
    if len(weights) != len(tickers):
        print(json.dumps({"error": "Number of weights must match number of tickers."}))
        sys.exit(1)

    w_sum = sum(weights)
    if abs(w_sum - 1.0) > 0.001:
        weights = [w / w_sum for w in weights]

    all_errors = []

    try:
        portfolio_returns, port_errors = get_portfolio_returns(
            tickers, weights, start_date, end_date, frequency
        )
        all_errors.extend(port_errors)
    except Exception as e:
        print(json.dumps({"error": f"Portfolio return computation failed: {e}"}))
        sys.exit(1)

    try:
        ff_factors = download_ff_factors(model, frequency)
    except Exception as e:
        print(json.dumps({"error": f"Failed to download Fama-French factors: {e}"}))
        sys.exit(1)

    try:
        result = run_regression(portfolio_returns, ff_factors, model, frequency)
    except Exception as e:
        print(json.dumps({"error": f"Regression failed: {e}"}))
        sys.exit(1)

    # Rolling betas
    merged = result.pop("merged_data")
    factor_cols = result.pop("factor_cols")
    ann_factor = result.pop("ann_factor")

    rolling_window = 12 if frequency == "monthly" else 252
    rolling_betas = compute_rolling_betas(merged, factor_cols, window=rolling_window)

    if result["observations"] < 24:
        all_errors.append(
            f"Only {result['observations']} observations; results may be unreliable. "
            "Recommend at least 24 months of data."
        )

    output = {
        **result,
        "rolling_betas": rolling_betas,
        "model_used": model,
        "frequency_used": frequency,
        "errors": all_errors,
    }

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
