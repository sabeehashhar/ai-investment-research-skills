# Provider Template: fama-french-regression

## Overview
This template describes how to integrate an alternative data provider for the `fama-french-regression` skill. The skill uses the Kenneth French Data Library for factor data and yfinance for equity price history by default. A custom provider can replace either or both sources.

## Required Data

### 1. Portfolio Return Series
A time series of portfolio (or single-asset) total returns at the requested frequency.

| Field | Type | Description |
|-------|------|-------------|
| `date` | `str` | Period end date (`YYYY-MM-DD`) |
| `portfolio_return` | `float` | Decimal return for the period |

### 2. Factor Return Series
Daily or monthly returns for the following factors, depending on the model requested:

| Factor | Description | Model(s) |
|--------|-------------|----------|
| `Mkt-RF` | Market excess return (market return minus risk-free rate) | 3F, 5F, 6F |
| `SMB` | Small-minus-big (size factor) | 3F, 5F, 6F |
| `HML` | High-minus-low (value factor) | 3F, 5F, 6F |
| `RMW` | Robust-minus-weak (profitability factor) | 5F, 6F |
| `CMA` | Conservative-minus-aggressive (investment factor) | 5F, 6F |
| `Mom` | Momentum factor (winners minus losers) | 6F |
| `RF` | Risk-free rate | All models (used for excess return calculation) |

### 3. Risk-Free Rate
The risk-free rate (`RF`) must be provided at the same frequency as the factor and portfolio returns. It is used to convert gross returns to excess returns.

## Integration Notes
- The script expects a merged DataFrame with columns: `portfolio_excess_return`, `Mkt-RF`, `SMB`, `HML`, and optionally `RMW`, `CMA`, `Mom`.
- All values should be decimal returns (e.g. 0.01 for 1%).
- Date index must be a `pandas.DatetimeIndex`.

## Replacing the Default Source
To substitute a provider:
1. Implement a loader function matching the interface in `scripts/run_fama_french_regression.py`.
2. Return a `pandas.DataFrame` with the columns described above.
3. Pass the DataFrame directly to the regression function.

## No Proprietary IDs in This File
This template intentionally contains no provider-specific field IDs, database names, or access credentials. Those belong in `_providers-internal/`.
