# Data Contract — Due Diligence Index Provider Relationship

**Version:** v1.0
**Last updated:** 2026-05-28

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_ticker` | string | Exchange ticker or investment ID for the ETF under evaluation |

---

## Retrieved Concepts

| Concept Name | Type | Description |
|---|---|---|
| `primary_benchmark` | string | The fund's stated benchmark index name or ID |
| `index_provider_name` | string | Name of the organization that constructs and licenses the benchmark index |
| `index_inception_date` | date | The date the benchmark index was launched |
| `fund_inception_date` | date | The date the fund was launched |
| `benchmark_change_history` | list | Documented history of benchmark changes: dates, prior index, new index, stated rationale |
| `benchmark_relationship_tenure` | decimal | Years the fund has tracked its current benchmark index |
| `index_provider_aum_licensed` | decimal | Total AUM licensed to products tracking this index provider's indexes (USD, billions) |
| `index_provider_product_count` | integer | Number of funds/products tracking indexes from this provider |
| `index_provider_reputation_note` | qualitative | Research commentary on the index provider's credibility, independence, and institutional standing |
| `aum_concentration_single_provider` | decimal | Percentage of the ETF firm's total licensed AUM concentrated in a single index provider (%) |
| `related_party_flag` | boolean | Whether the index provider is affiliated with or owned by the same parent entity as the ETF provider |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `relationship_quality_rating` | string | Overall rating: Strong / Adequate / Developing / Concerns Identified |
| `relationship_narrative` | qualitative | 2–3 sentence summary of relationship quality, benchmark change history, and flags |
