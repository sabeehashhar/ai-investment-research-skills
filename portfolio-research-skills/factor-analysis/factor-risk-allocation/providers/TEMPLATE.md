# Provider Template: factor-risk-allocation

## Overview
This template describes the data interface for the `factor-risk-allocation` skill. The default implementation uses yfinance for equity prices and the Kenneth French Data Library for factor returns. A custom provider can replace either source.

## Required Data

### 1. Portfolio Return Series
Monthly total returns for the portfolio.

| Field | Type | Description |
|-------|------|-------------|
| `date` | `str` | Month-end date (`YYYY-MM-DD`) |
| `portfolio_return` | `float` | Decimal total return for the month |

### 2. Fama-French 5-Factor Returns (Monthly)
Monthly factor return series required for the variance decomposition.

| Factor | Description |
|--------|-------------|
| `Mkt-RF` | Market excess return |
| `SMB` | Small-minus-big (size) |
| `HML` | High-minus-low (value) |
| `RMW` | Robust-minus-weak (profitability) |
| `CMA` | Conservative-minus-aggressive (investment) |
| `RF` | Risk-free rate (used to compute excess portfolio return) |

All values should be decimal returns (e.g. 0.01 = 1%).

## Variance Decomposition Method
The script uses the following approach:
1. Estimate `β = [β_MktRF, β_SMB, β_HML, β_RMW, β_CMA]` via OLS.
2. Compute the 5×5 factor covariance matrix `Σ_F` from the historical factor returns.
3. Systematic variance = `β' Σ_F β`.
4. Idiosyncratic variance = total portfolio variance − systematic variance.
5. Per-factor marginal contribution via sequential addition of each factor's row/column in `Σ_F`.

## Integration Notes
- A custom provider must supply a merged `pandas.DataFrame` with columns:
  `portfolio_excess_return`, `Mkt-RF`, `SMB`, `HML`, `RMW`, `CMA`.
- The date index must be a `pandas.DatetimeIndex` at month-end frequency.

## No Proprietary IDs in This File
Provider-specific field names, database identifiers, and API credentials belong in `_providers-internal/`. This file is intentionally free of such information.
