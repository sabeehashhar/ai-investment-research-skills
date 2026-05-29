# Provider Template: factor-exposure-matching

## Overview
This template describes the data interface for the `factor-exposure-matching` skill. The default implementation uses yfinance for equity prices and the Kenneth French Data Library for factor returns. A custom provider can replace either source.

## Required Data

### 1. Target Portfolio Return Series
Monthly total returns for the target (model) portfolio.

| Field | Type | Description |
|-------|------|-------------|
| `date` | `str` | Month-end date (`YYYY-MM-DD`) |
| `target_return` | `float` | Decimal total return for the month |

### 2. Candidate Return Series
Monthly total returns for each candidate instrument. One series per candidate.

| Field | Type | Description |
|-------|------|-------------|
| `date` | `str` | Month-end date (`YYYY-MM-DD`) |
| `{ticker}_return` | `float` | Decimal total return for that candidate |

### 3. Fama-French Factor Returns (Monthly)
Used to compute factor loadings for the target and each candidate.

| Factor | Description |
|--------|-------------|
| `Mkt-RF` | Market excess return |
| `SMB` | Small-minus-big (size) |
| `HML` | High-minus-low (value) |
| `RF` | Risk-free rate |

All values should be decimal returns.

## Optimisation Interface
The optimiser minimises:
```
Σ_i (β_target_i - Σ_j w_j * β_candidate_j_i)²
```
where `i` indexes factors and `j` indexes candidates.

Subject to:
- `w_j ≥ 0` for all `j`
- `Σ_j w_j = 1`

A custom provider can supply pre-computed factor loadings for the target and each candidate if available from an internal system, bypassing the yfinance + OLS pipeline.

## No Proprietary IDs in This File
Provider-specific field names, database identifiers, and API credentials belong in `_providers-internal/`. This file is intentionally free of such information.
