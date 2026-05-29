# Provider Mapping Template: portfolio-risk-analytics

> Copy this file to `_providers-internal/[provider-name]/portfolio-risk-analytics.md` and fill in provider-specific details.
> This public version contains NO proprietary field IDs.

---

## Coverage Summary

| Item | Detail |
|------|--------|
| Provider Name | _[fill in]_ |
| Price Data Type | _[e.g., total return adjusted close]_ |
| Risk-Free Rate Source | _[e.g., FRED 3-month T-bill, central bank rate]_ |
| Update Frequency | _[e.g., daily EOD]_ |
| History Depth | _[e.g., 20 years for major indices]_ |
| Authentication | _[e.g., env var API key]_ |

---

## Mapping Table

| Concept | Provider Field | Tool/Endpoint | Notes |
|---------|---------------|---------------|-------|
| Adjusted close price history | _[fill in]_ | _[fill in]_ | _[total return, dividend-adjusted]_ |
| Security identifier | _[fill in]_ | _[fill in]_ | _[ticker, ISIN, or internal ID]_ |
| Benchmark price history | _[fill in]_ | _[fill in]_ | _[same source or different endpoint]_ |
| Risk-free rate (annualised) | _[fill in]_ | _[fill in]_ | _[e.g., 3-month T-bill; used for Sharpe context]_ |

---

## Retrieval Notes

1. **Lookback resolution**: The default implementation maps `"3y"` to 3 calendar years before today. Adjust for providers that use business-day or 252-day conventions.
2. **Monthly resampling**: Daily prices are resampled to month-end for all risk calculations. Ensure the provider's price series supports daily granularity.
3. **Risk-free rate**: Set the `FRED_API_KEY` environment variable to enable automatic FRED lookups. Without it, the script defaults to 4.5% annual. For other providers, override the `fetch_risk_free_rate()` function.
4. **VaR/CVaR**: Computed using historical simulation (empirical return distribution). No parametric assumptions. Minimum 24 monthly observations recommended.
5. **Beta calculation**: OLS regression of portfolio monthly returns on benchmark monthly returns. Requires at least 3 aligned observations.

---

## Known Gotchas

- Rolling volatility windows shorter than `rolling_window` months are excluded from the output series.
- Drawdown recovery is marked `null` if the portfolio has not recovered to its prior peak by the end date.
- Historical VaR is sensitive to the lookback window — a 1-year lookback during low-vol regimes will understate tail risk.
- Beta estimated over short periods (< 1 year) can be noisy. Interpret with caution.
