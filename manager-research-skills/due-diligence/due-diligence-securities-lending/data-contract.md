# Data Contract — Due Diligence Securities Lending

**Version:** v1.0
**Last updated:** 2026-05-28

**Important note:** All concepts in this skill are qualitative. No structured datapoint IDs exist for securities lending program details in most data providers. This contract defines the concepts by name and description so that agents know what to look for in analyst research narratives and direct provider disclosures.

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_ticker` | string | Exchange ticker or investment ID for the fund under analysis |

---

## Retrieved Concepts (Qualitative — from analyst research or direct disclosure)

| Concept Name | Type | Description |
|---|---|---|
| `analyst_research_narrative` | qualitative | Full analyst research text; primary source for all securities lending details |
| `securities_lending_program` | qualitative | Whether the fund lends securities; maximum on-loan percentage permitted |
| `collateral_type` | qualitative | Type of collateral accepted: cash, government securities, equities, or mixed |
| `collateral_overcollateralization_pct` | qualitative | Overcollateralization margin: e.g., 102%, 105%, or "not disclosed" |
| `revenue_sharing_pct` | qualitative | Percentage of gross lending revenue returned to fund investors |
| `revenue_retained_by_agent_pct` | qualitative | Percentage of gross lending revenue retained by the lending agent |
| `lending_counterparty_risk` | qualitative | Description of counterparty concentration limits and risk controls |
| `indemnification_flag` | qualitative | Whether the fund manager or agent provides indemnification against counterparty default |
| `affiliated_lending_agent_flag` | qualitative | Whether the lending agent is an affiliate of the fund manager (conflict of interest indicator) |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `program_status` | string | Active / Not Active / Not Determinable — Requires Inquiry |
| `open_items` | list | Specific questions to pose to the fund provider about the lending program |
| `lending_assessment` | string | Overall assessment: Favorable / Standard / Requires Inquiry / Not Applicable |
| `lending_narrative` | qualitative | 2–3 sentence summary of known facts and key open items |
