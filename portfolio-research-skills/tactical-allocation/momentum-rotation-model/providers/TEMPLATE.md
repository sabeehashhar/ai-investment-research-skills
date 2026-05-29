# Provider Template — momentum-rotation-model

This skill uses publicly available market data sources only.

## Data Sources

| Source | Purpose | Access Method |
|---|---|---|
| Yahoo Finance (via yfinance) | Historical adjusted close prices for momentum score calculation and backtest | Python: `yfinance.download()` |

## Adding a Provider

To integrate a proprietary data provider (e.g. internal total return index, alternative momentum signals):

1. Create `_providers-internal/<provider-name>/field-mappings.md` (gitignored).
2. Implement a fetch function returning a `pandas.DataFrame` with DatetimeIndex and one column per ticker (adjusted close or total return prices).
3. Pass `data_provider` in the input JSON.
4. Add a dispatch branch in `run_momentum_rotation.py` that calls your provider's fetch function when `data_provider` matches.

## Alternative Momentum Signals
To add alternative momentum definitions (e.g. risk-adjusted momentum, earnings momentum):
- Add signal type to `_providers-internal/<provider-name>/momentum-signals.md` (gitignored).
- Implement the signal computation in a separate function alongside `compute_momentum_score()`.

## Notes
- No proprietary field IDs, database names, or API keys belong in this file.
- All provider-specific configuration must live under `_providers-internal/` (gitignored).
