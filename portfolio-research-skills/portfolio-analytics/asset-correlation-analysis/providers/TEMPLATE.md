# Provider Mapping Template: asset-correlation-analysis

> Copy this file to `_providers-internal/[provider-name]/asset-correlation-analysis.md` and fill in provider-specific details.
> This public version contains NO proprietary field IDs.

---

## Coverage Summary

| Item | Detail |
|------|--------|
| Provider Name | _[fill in]_ |
| Return Data Type | _[e.g., total return, price return]_ |
| Return Frequency Available | _[e.g., daily, weekly, monthly]_ |
| Universe Coverage | _[e.g., US equities, global ETFs, fixed income, alternatives]_ |
| Authentication | _[fill in]_ |

---

## Mapping Table

| Concept | Provider Field | Tool/Endpoint | Notes |
|---------|---------------|---------------|-------|
| Adjusted close / total return price | _[fill in]_ | _[fill in]_ | _[dividend-adjusted price for return computation]_ |
| Security identifier | _[fill in]_ | _[fill in]_ | _[ticker, ISIN, or internal ID]_ |
| Return frequency (daily/monthly) | _[fill in]_ | _[fill in]_ | _[specify if provider only offers one frequency]_ |

---

## Retrieval Notes

1. **Return frequency**: The default implementation downloads daily prices and resamples to month-end for monthly returns. For daily correlations, daily adjusted close prices are used directly.
2. **Rolling window**: The `--rolling-window` argument is in months (for monthly frequency) or days (for daily frequency). A window of 3 months ≈ 60 trading days.
3. **Missing data**: Tickers missing more data than the rolling window size are dropped. Other tickers are retained with available overlapping dates.
4. **Pair key format**: Rolling correlation keys use `"TICKER1/TICKER2"` in alphabetical order. Ensure downstream consumers parse this consistently.

---

## Known Gotchas

- Correlations computed over short windows (< 12 months) are highly sensitive to outlier months.
- High correlations during crisis periods (correlation convergence) can make diversification appear weaker than it is in normal regimes — the rolling chart helps visualise this.
- Daily vs monthly correlations can differ substantially due to microstructure noise in daily returns.
- If two tickers have no overlapping trading days, their correlation is `NaN` and they are excluded from the matrix.
