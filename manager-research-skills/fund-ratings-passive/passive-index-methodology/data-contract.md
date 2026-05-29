# Data Contract — Passive Index Methodology

This document defines every data concept required by the Passive Index Methodology skill. Concept names are provider-agnostic. Mapping to specific provider IDs is in `providers/`.

---

## Concepts

| Concept | Type | Description | Used In Steps |
|---|---|---|---|
| `index_name` | string | Full name of the index the fund is designed to track | Steps 1, 6 |
| `index_provider` | string | Organisation that constructs and maintains the index | Steps 1, 2 |
| `index_provider_tier` | enum: Tier 1 / Tier 2 / Tier 3 | Classification of the index provider by track record, transparency, and adoption breadth | Step 2 |
| `primary_benchmark` | string | Primary benchmark field from fund data, used to identify the tracked index | Step 1 |
| `weighting_scheme` | string | How securities are weighted in the index (e.g., market-cap, equal, fundamental, factor-tilted, optimised) | Step 3 |
| `inclusion_criteria` | text (qualitative) | Rules that determine which securities are eligible for inclusion: market cap minimums, liquidity requirements, credit rating floors, domicile filters | Step 3 |
| `exclusion_criteria` | text (qualitative) | Rules that remove securities: ESG/SRI screens, sector exclusions, geographic restrictions | Step 3 |
| `reconstitution_frequency` | enum: Monthly / Quarterly / Semi-Annual / Annual | How often the index membership and weights are formally reviewed and updated | Step 4 |
| `buffer_rules_flag` | boolean | Whether the index uses threshold buffer zones to reduce unnecessary turnover at reconstitution | Step 4 |
| `committee_discretion_flag` | boolean | Whether human committee discretion enters the reconstitution or eligibility process | Step 4 |
| `index_live_history_years` | float | Number of years the index has a live (non-back-tested) performance track record | Step 5 |
| `methodology_transparency_flag` | boolean | Whether a publicly available, full methodology document exists for the index | Step 5 |
| `conflict_of_interest_flag` | boolean | Whether the index was created by or is exclusively licensed to the fund manager | Steps 1, 5 |
| `index_methodology_verdict` | enum: Sound / Adequate / Concerns | Final verdict on index construction quality, incorporating all red flag assessments | Step 6 |
