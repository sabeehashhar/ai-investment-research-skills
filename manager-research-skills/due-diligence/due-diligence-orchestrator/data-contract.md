# Data Contract — Due Diligence Orchestrator

**Version:** v1.0
**Last updated:** 2026-05-28

This contract defines the data concepts the due diligence Orchestrator skill requires. Most of these are passed through to sub-skills; the orchestrator itself retrieves only the fields needed for the eligibility gate and fund identity confirmation.

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_ticker` | string | Exchange ticker symbol provided by the user |
| `fund_name` | string | Full legal name of the fund (resolved from ticker) |
| `fund_id` | string | Provider-internal unique investment identifier |

---

## Eligibility Gate Concepts

| Concept Name | Type | Description |
|---|---|---|
| `is_index_fund` | boolean | Whether the fund is a passive, index-tracking vehicle |
| `asset_class` | string | Broad asset class: equity, fixed income, multi-asset |
| `category_name` | string | Peer-group category label |
| `inception_date` | date | Fund launch date, used to assess minimum history threshold |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `ddq_scorecard` | object | Structured table of verdicts and findings from all 8 sub-skills |
| `overall_verdict` | string | Consolidated verdict: Pass / Review / Fail |
| `open_items` | list | List of items that could not be assessed from structured data and require direct provider inquiry |
| `narrative_summary` | qualitative | 3–5 paragraph prose summary covering strengths, concerns, open items, and recommendation |
