# Provider Template — volatility-targeting-model

This skill uses publicly available market data sources only for price data.

## Data Sources

| Source | Purpose | Access Method |
|---|---|---|
| Yahoo Finance (via yfinance) | Historical adjusted close prices for portfolio and safe-haven assets | Python: `yfinance.download()` |

## Morningstar Integration

This skill supports an optional Morningstar valuation-aware volatility scalar. The scalar is applied when `morningstar_star_override` is passed as a pre-computed weighted-average star rating.

To retrieve Morningstar star ratings programmatically for use with this skill:
- Field mappings, database names, and query patterns are documented in `_providers-internal/morningstar/` (gitignored).
- The `morningstar_star_override` input accepts a pre-computed float; the provider layer is responsible for fetching and aggregating star ratings before passing them to the script.

## Adding a Price Data Provider

To integrate a proprietary price data source:

1. Create `_providers-internal/<provider-name>/field-mappings.md` (gitignored).
2. Implement a fetch function returning a `pandas.DataFrame` with DatetimeIndex and one column per ticker (adjusted close or total return).
3. Pass `data_provider` in the input JSON.
4. Add a dispatch branch in `run_volatility_targeting.py` calling your provider when `data_provider` matches.

## Notes
- No proprietary field IDs, database names, or API keys belong in this file.
- All provider-specific configuration must live under `_providers-internal/` (gitignored).
