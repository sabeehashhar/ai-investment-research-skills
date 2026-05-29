#!/usr/bin/env python3
"""
run_pca_analysis.py
-------------------
Principal Component Analysis on a set of equity return series.

Usage:
    python run_pca_analysis.py \
        --tickers AAPL MSFT GOOGL AMZN JPM GS XOM CVX \
        --lookback_period 5y \
        --n_components 5 \
        --return_frequency monthly

Prints a single JSON object to stdout.
"""

import argparse
import json
import sys
import warnings
from datetime import date, timedelta

import numpy as np
import pandas as pd
import yfinance as yf
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")


def parse_lookback(lookback_period: str) -> str:
    """Convert lookback period string to start_date string (YYYY-MM-DD)."""
    today = date.today()
    s = lookback_period.strip().lower()

    if s.endswith("y"):
        years = int(s[:-1])
        start = date(today.year - years, today.month, today.day)
    elif s.endswith("m"):
        months = int(s[:-1])
        year_delta = months // 12
        month_delta = months % 12
        new_month = today.month - month_delta
        new_year = today.year - year_delta
        if new_month <= 0:
            new_month += 12
            new_year -= 1
        start = date(new_year, new_month, today.day)
    elif s.endswith("d"):
        days = int(s[:-1])
        start = today - timedelta(days=days)
    else:
        raise ValueError(f"Unrecognised lookback_period format: {lookback_period}. Use e.g. '5y', '18m', '500d'.")

    return start.isoformat()


def download_returns(tickers: list, start_date: str, end_date: str, frequency: str):
    """Download prices and compute returns for each ticker."""
    price_data = {}
    errors = []
    excluded = []

    for ticker in tickers:
        try:
            hist = yf.download(ticker, start=start_date, end=end_date, progress=False, auto_adjust=True)
            if hist.empty:
                errors.append(f"No data for {ticker}; excluding.")
                excluded.append(ticker)
                continue
            if isinstance(hist.columns, pd.MultiIndex):
                close = hist["Close"][ticker] if ticker in hist["Close"].columns else hist["Close"].iloc[:, 0]
            else:
                close = hist["Close"]
            price_data[ticker] = close
        except Exception as e:
            errors.append(f"Failed to download {ticker}: {e}")
            excluded.append(ticker)

    if not price_data:
        raise ValueError("No price data could be retrieved for any ticker.")

    prices = pd.DataFrame(price_data).dropna()
    daily_returns = prices.pct_change().dropna()

    if frequency == "monthly":
        returns = (1 + daily_returns).resample("ME").prod() - 1
    else:
        returns = daily_returns

    return returns, excluded, errors


def run_pca(returns_df: pd.DataFrame, n_components: int):
    """Run PCA on the return matrix. Returns fitted PCA and standardised data."""
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(returns_df.values)

    pca = PCA(n_components=n_components)
    X_pca = pca.fit_transform(X_scaled)

    return pca, X_pca, scaler


def build_output(
    pca: PCA,
    X_pca: np.ndarray,
    returns_df: pd.DataFrame,
    n_components: int,
    excluded: list,
    errors: list,
    frequency: str,
) -> dict:
    """Assemble the JSON-serialisable output dict."""
    tickers = list(returns_df.columns)
    dates = [d.strftime("%Y-%m-%d") for d in returns_df.index]

    evr = [round(float(v), 8) for v in pca.explained_variance_ratio_]
    cumulative_evr = [round(float(v), 8) for v in np.cumsum(pca.explained_variance_ratio_)]

    # Number of components for 90% variance
    n_for_90 = int(np.searchsorted(np.cumsum(pca.explained_variance_ratio_), 0.90) + 1)
    n_for_90 = min(n_for_90, n_components)

    # Component loadings (eigenvectors): shape (n_components, n_features)
    component_loadings = []
    for i in range(n_components):
        loadings_dict = {
            tickers[j]: round(float(pca.components_[i, j]), 6)
            for j in range(len(tickers))
        }
        component_loadings.append({
            "component_id": f"PC{i + 1}",
            "explained_variance_ratio": evr[i],
            "loadings": loadings_dict,
        })

    # PC return series: project returns onto eigenvectors
    component_return_series = {}
    for i in range(n_components):
        pc_id = f"PC{i + 1}"
        component_return_series[pc_id] = {
            dates[t]: round(float(X_pca[t, i]), 8)
            for t in range(len(dates))
        }

    return {
        "explained_variance_ratio": evr,
        "cumulative_explained_variance": cumulative_evr,
        "component_loadings": component_loadings,
        "component_return_series": component_return_series,
        "n_components_for_90pct_variance": n_for_90,
        "n_tickers_used": len(tickers),
        "n_observations": int(len(returns_df)),
        "tickers_excluded": excluded,
        "return_frequency_used": frequency,
        "errors": errors,
    }


def parse_args():
    parser = argparse.ArgumentParser(description="PCA on Equity Returns")
    parser.add_argument("--tickers", nargs="+", required=True)
    parser.add_argument("--lookback_period", required=True, help="e.g. 5y, 18m, 500d")
    parser.add_argument("--n_components", type=int, default=None)
    parser.add_argument("--return_frequency", default="monthly", choices=["daily", "monthly"])
    return parser.parse_args()


def main():
    args = parse_args()

    tickers = args.tickers
    lookback_period = args.lookback_period
    return_frequency = args.return_frequency

    if len(tickers) < 3:
        print(json.dumps({"error": "At least 3 tickers are required for PCA."}))
        sys.exit(1)

    # Parse lookback to start_date
    try:
        start_date = parse_lookback(lookback_period)
    except ValueError as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)

    end_date = date.today().isoformat()

    # Download returns
    try:
        returns_df, excluded, errors = download_returns(tickers, start_date, end_date, return_frequency)
    except Exception as e:
        print(json.dumps({"error": f"Failed to download returns: {e}"}))
        sys.exit(1)

    available_tickers = [t for t in tickers if t in returns_df.columns]

    if len(available_tickers) < 3:
        print(json.dumps({"error": "Fewer than 3 tickers have data. Provide a broader ticker list."}))
        sys.exit(1)

    returns_df = returns_df[available_tickers].dropna()

    n_tickers = len(available_tickers)
    n_obs = len(returns_df)

    if n_obs < n_tickers:
        errors.append(
            f"Number of observations ({n_obs}) is less than number of tickers ({n_tickers}). "
            "PCA results may be unreliable. Consider reducing n_components or using a longer lookback."
        )

    n_components = args.n_components if args.n_components else min(5, n_tickers)
    n_components = min(n_components, n_tickers, n_obs)

    if n_components < 1:
        print(json.dumps({"error": "Cannot extract any components with the available data."}))
        sys.exit(1)

    # Run PCA
    try:
        pca, X_pca, scaler = run_pca(returns_df, n_components)
    except Exception as e:
        print(json.dumps({"error": f"PCA failed: {e}"}))
        sys.exit(1)

    output = build_output(pca, X_pca, returns_df, n_components, excluded, errors, return_frequency)
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
