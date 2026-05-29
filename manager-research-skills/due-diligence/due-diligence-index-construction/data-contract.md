# Data Contract — Due Diligence Index Construction

**Version:** v1.0
**Last updated:** 2026-05-28

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_ticker` | string | Exchange ticker or investment ID for the fund under analysis |

---

## Retrieved Concepts

| Concept Name | Type | Description |
|---|---|---|
| `primary_benchmark` | string | Name of the index the fund tracks |
| `is_index_fund` | boolean | Confirms the fund is a passive index-tracking vehicle |
| `index_weighting` | string | Index weighting methodology: market-cap / equal / modified cap / factor-tilted / proprietary |
| `num_holdings` | integer | Total number of distinct index constituents held by the fund |
| `pct_assets_top10` | decimal | Percentage of fund assets held in the top 10 positions (%) |
| `sector_allocation` | list | List of sector name + percentage weight pairs |
| `country_allocation` | list | List of country/region name + percentage weight pairs |
| `primary_sector` | string | Primary sector classification assigned to the fund by the data provider |
| `equity_pct` | decimal | Percentage of fund assets in equities |
| `fixed_income_pct` | decimal | Percentage of fund assets in fixed income |
| `other_pct` | decimal | Percentage of fund assets in cash, derivatives, or other instruments |
| `analyst_research_narrative` | qualitative | Analyst research text covering index construction, known quirks, or structural concerns |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `index_dna_label` | string | Summary classification: Diversified / Moderately Concentrated / Highly Concentrated |
| `concentration_driver` | string | Primary driver of concentration: market cap, sector, country, factor, or other |
| `sector_concentration_flag` | boolean | True if any single sector exceeds 40% of the portfolio |
| `country_concentration_flag` | boolean | True if any single country exceeds 60% for an international/global fund |
| `construction_verdict` | string | Category verdict: Pass / Review / Fail |
| `construction_narrative` | qualitative | 2–3 sentence summary of index DNA and key structural flags |
