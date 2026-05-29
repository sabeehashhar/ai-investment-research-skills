# Data Contract — Due Diligence Index Provenance

**Version:** v1.0
**Last updated:** 2026-05-28

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_ticker` | string | Exchange ticker or investment ID for the fund under analysis |

---

## Retrieved Concepts — Structured

| Concept Name | Type | Description |
|---|---|---|
| `primary_benchmark` | string | Name and/or ID of the index the fund tracks |

---

## Retrieved Concepts — Qualitative (from analyst research or direct disclosure)

| Concept Name | Type | Description |
|---|---|---|
| `analyst_research_narrative` | qualitative | Primary source for index provider identity, history, and relationship details |
| `index_provider` | qualitative | Name of the organization that creates and maintains the index (e.g., MSCI, S&P, Russell, proprietary) |
| `index_inception_date` | qualitative | Date the index was first calculated on a live basis (not back-tested start date) |
| `index_live_history_years` | qualitative | Number of years of live (non-simulated) index history as of the analysis date |
| `index_backtested_flag` | qualitative | Whether the index's reported performance includes back-tested (simulated) periods; and if so, how many years |
| `firm_index_provider_relationship` | qualitative | Nature of the relationship: arms-length / custom / exclusive / not disclosed; governance quality |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `index_provider_tier` | string | Tier 1 (global established) / Tier 2 (regional/specialized) / Tier 3 (proprietary/custom) |
| `full_market_cycle_flag` | boolean | True if index has 7+ years live history covering at least one significant drawdown |
| `backtested_years` | decimal | Number of years of back-tested history in the index's reported track record |
| `open_items` | list | Specific questions for the fund provider on index inception, governance, and back-test transparency |
| `provenance_rating` | string | Established / Adequate / Limited / Back-Tested Only |
| `provenance_narrative` | qualitative | 2–3 sentence summary with rating rationale and key open item |
