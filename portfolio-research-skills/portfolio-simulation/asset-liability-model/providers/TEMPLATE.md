# Provider Template — asset-liability-model

This skill uses publicly available market data sources only.

## Data Sources

| Source | Purpose | Access Method |
|---|---|---|
| Yahoo Finance (via yfinance) | Historical adjusted close prices for asset return/volatility/correlation estimation | Python: `yfinance.download()` |

## Adding a Provider

To integrate a proprietary data provider (e.g. internal returns database, bond duration data):

1. Create `_providers-internal/<provider-name>/field-mappings.md` (gitignored).
2. Implement a fetch function returning the same structure as `fetch_asset_params()`:
   - `annual_returns`: dict mapping ticker → float
   - `annual_vols`: dict mapping ticker → float
   - `corr_matrix`: dict of dicts mapping ticker pair → float
3. For liability schedules with interest-rate sensitivity, implement a stochastic rate model in `_providers-internal/` and pass it to the ALM script via `rate_model` in the input JSON.
4. Add a dispatch branch in `run_asset_liability_model.py` for the provider.

## Notes
- No proprietary field IDs, database names, or API keys belong in this file.
- All provider-specific configuration must live under `_providers-internal/` (gitignored).
