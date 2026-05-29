# Provider Mapping Template

> Copy this file to `_providers-internal/[provider-name]/[skill-name].md` and fill in the Provider Field and Tool/Endpoint columns with the actual field IDs and access details for your data provider.
>
> **IMPORTANT**: This public template must contain NO proprietary field IDs. All provider-specific codes belong only in `_providers-internal/`.

---

## Coverage Summary

| Item | Detail |
|------|--------|
| Provider Name | _[fill in]_ |
| Coverage Universe | _[e.g., US equities, global ETFs, mutual funds]_ |
| Update Frequency | _[e.g., daily, weekly, real-time]_ |
| Authentication | _[e.g., API key via env var, OAuth, MCP session]_ |
| Rate Limits | _[e.g., 120 req/min, 10k/day]_ |
| Known Data Gaps | _[e.g., no coverage for ADRs, limited history pre-2000]_ |

---

## Mapping Table

Replace the `Concept` rows with the semantic concepts relevant to your skill. Fill in the `Provider Field` and `Tool/Endpoint` columns in your private copy only.

| Concept | Provider Field | Tool/Endpoint | Notes |
|---------|---------------|---------------|-------|
| Security identifier | _[fill in]_ | _[fill in]_ | _[e.g., accepts ticker or ISIN]_ |
| Price / return history | _[fill in]_ | _[fill in]_ | _[e.g., adjusted close, total return]_ |
| Fundamental metric 1 | _[fill in]_ | _[fill in]_ | _[describe the field]_ |
| Fundamental metric 2 | _[fill in]_ | _[fill in]_ | _[describe the field]_ |
| Fundamental metric 3 | _[fill in]_ | _[fill in]_ | _[describe the field]_ |
| Quality/rating field | _[fill in]_ | _[fill in]_ | _[e.g., categorical or numeric]_ |
| Risk metric | _[fill in]_ | _[fill in]_ | _[describe the field]_ |
| ESG / sustainability | _[fill in]_ | _[fill in]_ | _[describe the field]_ |

Add or remove rows as needed for your specific skill.

---

## Retrieval Notes

Describe the general retrieval pattern for this provider:

1. **Identifier resolution** — how to convert a ticker or ISIN to the provider's internal ID.
2. **Batch vs. single fetch** — does the provider support batching multiple securities in one call?
3. **History depth** — how far back does the data go? Are there gaps for older tickers?
4. **Handling missing values** — what does the provider return for unavailable fields (null, empty string, 0)?
5. **Pagination** — if the result set is large, describe the pagination pattern.

---

## Known Gotchas

List any edge cases or common failure modes discovered during implementation:

- _[e.g., Delisted tickers may return empty DataFrames from yfinance — always check `len(df) > 0` before processing]_
- _[e.g., FRED series codes differ by country; use the correct series for your target geography]_
- _[e.g., Factor data from the French library uses a different date format — parse with `pd.to_datetime(..., format='%Y%m')`]_
- _[Add more as discovered]_

---

## Example Call (pseudocode)

```python
# Replace with actual provider call pattern in your private mapping file.
# This section is illustrative only.

identifier = resolve_id(ticker)          # Step 1: resolve to provider ID
data = fetch_fields(identifier, fields)  # Step 2: fetch required fields
result = transform(data)                 # Step 3: map to data-contract output schema
```
