# Provider Mapping Template: portfolio-backtest

> Copy this file to `_providers-internal/[provider-name]/portfolio-backtest.md` and fill in provider-specific details.
> This public version contains NO proprietary field IDs.

---

## Coverage Summary

| Item | Detail |
|------|--------|
| Provider Name | _[fill in]_ |
| Coverage Universe | _[e.g., US equities, ETFs, mutual funds, global indices]_ |
| Price Data Type | _[e.g., adjusted close / total return index]_ |
| Update Frequency | _[e.g., daily end-of-day]_ |
| History Depth | _[e.g., back to 1993 for most US equities]_ |
| Authentication | _[e.g., no key required / API key / MCP session]_ |

---

## Mapping Table

| Concept | Provider Field | Tool/Endpoint | Notes |
|---------|---------------|---------------|-------|
| Adjusted close price | _[fill in]_ | _[fill in]_ | _[must reflect dividends and splits]_ |
| Ticker / security identifier | _[fill in]_ | _[fill in]_ | _[format: exchange ticker, ISIN, or internal ID]_ |
| Price history start date | _[fill in]_ | _[fill in]_ | _[earliest available date for the security]_ |
| Benchmark price history | _[fill in]_ | _[fill in]_ | _[same source or different endpoint?]_ |
| Risk-free rate (optional) | _[fill in]_ | _[fill in]_ | _[used for Sharpe/Sortino; e.g., FRED 3-month T-bill]_ |

---

## Retrieval Notes

1. **Price data**: The default implementation uses `yfinance` with `auto_adjust=True` to obtain total-return adjusted close prices. Substitute with your provider's equivalent endpoint.
2. **Resampling**: Prices are resampled to month-end before return computation. Ensure your provider can supply daily prices for this resampling to work correctly.
3. **Missing data**: Tickers with fewer than 2 monthly observations in the requested window are dropped automatically. The `tickers_dropped` output field lists any exclusions.
4. **Benchmark**: By default, `SPY` is used as a benchmark. Override with any ticker available in your provider.
5. **Risk-free rate**: The default script uses `rf = 0` for Sharpe/Sortino. To use FRED data, set the `FRED_API_KEY` environment variable.

---

## Known Gotchas

- Delisted or OTC tickers may return empty DataFrames — always check `tickers_dropped` in the output.
- Survivorship bias: yfinance only returns data for currently listed (or recently delisted) securities. Historic backtests on curated universes may be survivorship-biased.
- Adjusted prices prior to 1993 are less reliable for many ETFs.
- Monthly resampling uses month-end dates; if a month-end falls on a weekend/holiday, the last available trading day is used.
