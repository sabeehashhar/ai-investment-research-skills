# Provider Mapping Template: portfolio-holdings-quality

> Copy this file to `_providers-internal/[provider-name]/portfolio-holdings-quality.md` and fill in provider-specific details.
> This public version contains NO proprietary field IDs.
>
> For Morningstar-specific field IDs (moat, star rating, price-to-fair-value, ESG), see the private copy at
> `_providers-internal/morningstar/portfolio-holdings-quality.md` (gitignored).

---

## Coverage Summary

| Item | Detail |
|------|--------|
| Provider Name | _[fill in]_ |
| Moat / Quality Rating Coverage | _[e.g., ~1,600 analyst-covered equities globally]_ |
| Valuation Estimate Coverage | _[e.g., available where analyst assigns a fair value]_ |
| ESG Coverage | _[e.g., Sustainalytics-sourced, ~14,000 companies]_ |
| Update Frequency | _[e.g., star ratings update daily; moat/FV update when analyst revises]_ |
| Authentication | _[e.g., Morningstar Direct MCP session]_ |

---

## Mapping Table

| Concept | Provider Field | Tool/Endpoint | Notes |
|---------|---------------|---------------|-------|
| Security identifier (internal) | _[fill in]_ | _[fill in]_ | _[e.g., resolve from ticker or ISIN]_ |
| Economic moat rating | _[fill in]_ | _[fill in]_ | _[Wide / Narrow / None; qualitative]_ |
| Morningstar star rating | _[fill in]_ | _[fill in]_ | _[1–5 integer; recalculated daily]_ |
| Price-to-fair-value | _[fill in]_ | _[fill in]_ | _[current price / analyst fair value estimate]_ |
| ESG risk score | _[fill in]_ | _[fill in]_ | _[numeric; lower = less risk; Sustainalytics source]_ |
| ESG risk category | _[fill in]_ | _[fill in]_ | _[Negligible / Low / Medium / High / Severe]_ |
| Analyst coverage flag | _[fill in]_ | _[fill in]_ | _[boolean; true if analyst covers the security]_ |

---

## Retrieval Notes

1. **ID resolution**: Exchange tickers must be resolved to the provider's internal security IDs before fetching quality fields. Use the provider's ID lookup tool.
2. **Batch fetching**: Where possible, fetch all fields for all holdings in a single batch call to avoid rate limits.
3. **Null handling**: Securities without analyst coverage return `null` for moat, star rating, and P/FV. ESG scores may still be available for uncovered equities.
4. **Script handoff**: After fetching quality data via MCP, pass the collected data to `run_portfolio_holdings_quality.py` via the `--data` argument as a JSON array matching the schema in `data-contract.md`.
5. **Coverage rate**: If fewer than 50% of the portfolio by weight has analyst coverage, the `low_coverage_warning` flag will be set and aggregate metrics should be interpreted cautiously.

---

## Known Gotchas

- ETFs and fixed income securities typically have no moat rating or fair value estimate. Treat as uncovered.
- Star ratings change daily with price movements even if the underlying fair value estimate is unchanged.
- P/FV > 1 means the security trades above analyst fair value (potentially overvalued). P/FV < 1 means below fair value.
- ESG risk scores are point-in-time. ESG risk categories are updated less frequently.
- Some ADRs and foreign-listed securities may require their local-exchange ticker for ID lookup rather than the US ADR ticker.
