# Data Contract — Due Diligence Provider Assessment

**Version:** v1.0
**Last updated:** 2026-05-28

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_ticker` | string | Exchange ticker or investment ID for the fund under analysis |

---

## Retrieved Concepts — Tier 1 (Qualitative Rating)

| Concept Name | Type | Description |
|---|---|---|
| `firm_pillar_score` | string | Formal qualitative rating of the fund parent firm (e.g., High / Above Average / Average / Below Average / Low) |

---

## Retrieved Concepts — Tier 2 (Quantitative Bottom-Up)

| Concept Name | Type | Description |
|---|---|---|
| `firm_name` | string | Legal name of the fund management company |
| `firm_id` | string | Provider-internal identifier for the fund firm |
| `branding_name` | string | Commercial / marketing brand name of the fund family |
| `branding_id` | string | Provider-internal identifier for the brand entity |
| `fund_size_monthly` | decimal | Fund net assets (AUM) as reported monthly, USD millions |
| `inception_date` | date | Fund launch date; used to compute fund age |
| `fund_closure_date` | date | Date the fund was closed or liquidated; null if still active |
| `longest_manager_tenure` | decimal | Tenure in years of the longest-serving current portfolio manager |
| `avg_manager_tenure_months` | decimal | Average tenure in months across all current portfolio managers |
| `firm_manager_tenure_distribution` | list | Distribution of firm-wide AUM by PM tenure cohort (<3yr, 3–7yr, >7yr) |
| `analyst_research_narrative` | qualitative | Analyst research text covering firm culture, stewardship, organizational changes, and product history |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `assessment_tier_used` | string | Tier 1 (formal rating) / Tier 2 (bottom-up) / Both |
| `fund_age_years` | decimal | Computed fund age in years from inception_date to analysis date |
| `aum_viability_signal` | string | Viable / Subscale / Unviable based on fund_size_monthly thresholds |
| `provider_experience_rating` | string | Overall rating: Extensive / Established / Developing / Limited |
| `provider_narrative` | qualitative | 2–3 sentence summary with experience rating rationale and monitoring triggers |
