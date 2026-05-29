# Data Contract — Due Diligence Liquidity & Trading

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
| `daily_trading_volume` | decimal | Average daily trading volume in USD on the secondary market (ETF shares) |
| `average_spread` | decimal | Time-weighted average bid-ask spread as a percentage of mid-price |
| `fund_size_monthly` | decimal | Fund net assets (AUM) as reported monthly, USD millions |
| `primary_benchmark` | string | The fund's stated benchmark index; used to infer underlying asset liquidity class |
| `analyst_research_narrative` | qualitative | Analyst research text covering liquidity episodes, stress events, and trading characteristics |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `adv_aum_ratio` | decimal | Computed ratio of average daily volume to fund AUM (%) |
| `spread_classification` | string | Tight / Moderate / Wide based on defined thresholds |
| `underlying_liquidity_tier` | string | Inferred underlying asset liquidity: High / Moderate / Low |
| `stress_liquidity_flag` | boolean | True if analyst research flags a documented stress liquidity concern |
| `open_items` | list | Explicit list of items requiring direct provider inquiry (AP count, basket terms, etc.) |
| `liquidity_assessment` | string | Overall assessment: High / Adequate / Limited |
| `liquidity_narrative` | qualitative | 2–3 sentence summary with most important open item highlighted |
