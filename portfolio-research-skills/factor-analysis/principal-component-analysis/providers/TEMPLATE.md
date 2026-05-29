# Provider Template: principal-component-analysis

## Overview
This template describes the data interface for the `principal-component-analysis` skill. The default implementation uses yfinance for equity price history. A custom provider can supply the return matrix directly.

## Required Data

### Return Matrix
A matrix of asset returns used as input to PCA.

| Dimension | Description |
|-----------|-------------|
| Rows | Time periods (dates), at the requested frequency |
| Columns | Assets (tickers) |
| Values | Decimal total returns (e.g. 0.02 = 2%) |

The date index must be a `pandas.DatetimeIndex`.

## Standardisation
Before PCA is applied, the return matrix is standardised:
- Each column (asset) is demeaned and divided by its standard deviation.
- This ensures PCA captures correlation structure rather than being dominated by high-volatility assets.

## Custom Provider Interface
To substitute a data provider:
1. Produce a `pandas.DataFrame` with:
   - DatetimeIndex (rows = periods)
   - Columns = ticker symbols
   - Values = decimal returns
2. Pass the DataFrame directly to the PCA function in `scripts/run_pca_analysis.py`.

## Notes on PCA Computation
- Uses `sklearn.decomposition.PCA` with `n_components` as specified.
- PC return series are computed by projecting the standardised return matrix onto eigenvectors.
- Loadings (eigenvectors) are signed — the sign convention is stable within a single run but may differ between runs if the data changes.

## No Proprietary IDs in This File
Provider-specific field names, database identifiers, and API credentials belong in `_providers-internal/`. This file is intentionally free of such information.
