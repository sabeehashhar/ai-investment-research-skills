# Provider Mapping Template: portfolio-performance-attribution

> Copy this file to `_providers-internal/[provider-name]/portfolio-performance-attribution.md` and fill in provider-specific details.
> This public version contains NO proprietary field IDs.

---

## Coverage Summary

| Item | Detail |
|------|--------|
| Provider Name | _[fill in]_ |
| Return Data Type | _[e.g., total return index, adjusted close-based]_ |
| Benchmark Composition Source | _[e.g., provider's index data, manual weight file, index provider API]_ |
| Update Frequency | _[e.g., daily EOD]_ |
| Authentication | _[fill in]_ |

---

## Mapping Table

| Concept | Provider Field | Tool/Endpoint | Notes |
|---------|---------------|---------------|-------|
| Period total return for a security | _[fill in]_ | _[fill in]_ | _[adjusted for dividends and splits]_ |
| Benchmark composition weights | _[fill in]_ | _[fill in]_ | _[point-in-time weights at start of period recommended]_ |
| Benchmark period return | _[fill in]_ | _[fill in]_ | _[total return of the benchmark index]_ |
| Security identifier | _[fill in]_ | _[fill in]_ | _[ticker, ISIN, or internal ID]_ |

---

## Retrieval Notes

1. **Return calculation**: The default implementation uses adjusted close prices from yfinance, computing `(price_end / price_start) - 1` as the period return. Substitute with your provider's total return series.
2. **Benchmark weights**: For a true BHB analysis, benchmark weights at the **start of the period** are needed. Using end-of-period or average weights introduces a bias. The default equal-weight fallback avoids this by symmetry.
3. **Single-ticker benchmark**: When using a single ETF (e.g. SPY) as the benchmark, the script treats the ETF's total return as the benchmark return and uses each holding's own return as the per-holding benchmark return. This is appropriate for security-selection analysis.
4. **Missing data**: Any holding with no return data is assigned a return of 0 and flagged in `tickers_dropped`. This understates the portfolio return if the missing holding performed positively.

---

## Known Gotchas

- BHB attribution is arithmetic — effects sum to the active return. Geometric linking (Carino, Menchero) is not implemented by default.
- For multi-period attribution (e.g. monthly sub-periods linked), a separate aggregation step is needed.
- Short-period attribution (less than 1 month) is noisy and sensitive to intra-period price moves.
- If portfolio and benchmark hold entirely different securities, all active return is classified as "allocation effect" and selection/interaction are zero — this is mathematically correct but may not be analytically useful.
