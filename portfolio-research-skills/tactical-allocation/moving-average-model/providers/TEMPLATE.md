# Provider Template — moving-average-model

This skill uses publicly available market data sources only.

## Data Sources

| Source | Purpose | Access Method |
|---|---|---|
| Yahoo Finance (via yfinance) | Historical adjusted close prices for portfolio and safe-haven assets | Python: `yfinance.download()` |

## Adding a Provider

To integrate a proprietary data provider (e.g. internal total return index):

1. Create `_providers-internal/<provider-name>/field-mappings.md` (gitignored).
2. Implement a fetch function returning a `pandas.DataFrame` with DatetimeIndex and one column per ticker.
3. Pass `data_provider` in the input JSON.
4. Add a dispatch branch in `run_moving_average_model.py` calling your provider when `data_provider` matches.

## Alternative Signal Types
To add custom MA signal logic (e.g. dual MA with confirmation window, volatility-adjusted MA):
- Define the signal in `_providers-internal/<provider-name>/signal-definitions.md` (gitignored).
- Implement as an additional branch in the signal generation block.

## Notes
- No proprietary field IDs, database names, or API keys belong in this file.
- All provider-specific configuration must live under `_providers-internal/` (gitignored).
