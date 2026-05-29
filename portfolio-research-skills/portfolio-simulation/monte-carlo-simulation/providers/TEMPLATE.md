# Provider Template — monte-carlo-simulation

This skill uses publicly available market data sources only.

## Data Sources

| Source | Purpose | Access Method |
|---|---|---|
| Yahoo Finance (via yfinance) | Historical adjusted close prices for return/volatility/correlation estimation | Python: `yfinance.download()` |

## Adding a Provider

To integrate a proprietary data provider (e.g. internal returns database, alternative data feed):

1. Create a new file in `_providers-internal/<provider-name>/field-mappings.md` (gitignored).
2. Implement a fetch function that returns the same structure as `fetch_historical_params()` in the script:
   - `expected_returns`: dict mapping ticker → float (annualised)
   - `volatilities`: dict mapping ticker → float (annualised)
   - `correlation_matrix`: dict of dicts mapping ticker pair → float
3. Pass the provider name as `data_provider` in the input JSON.
4. Add a dispatch branch in `run_monte_carlo_simulation.py` that calls your provider's fetch function when `data_provider` matches.

## Notes
- No proprietary field IDs, database names, or API keys belong in this file.
- All provider-specific configuration must live under `_providers-internal/` (gitignored).
