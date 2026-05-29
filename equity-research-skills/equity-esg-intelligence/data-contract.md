# Data Contract — Equity ESG Intelligence

All concepts are provider-agnostic. Field IDs and tool names are defined in the relevant `providers/` adapter file.

| Concept Name | Type | Description |
|---|---|---|
| `esg_risk_score` | numeric | Overall ESG risk score; higher values indicate greater unmanaged ESG risk |
| `esg_risk_category` | string | ESG risk category label: Negligible / Low / Medium / High / Severe |
| `carbon_scope1_emissions` | numeric (tCO2e) | Direct greenhouse gas emissions from owned or controlled sources |
| `carbon_scope2_emissions` | numeric (tCO2e) | Indirect emissions from purchased electricity, heat, steam, or cooling |
| `carbon_scope3_emissions` | numeric (tCO2e) | All other indirect emissions in the upstream and downstream value chain |
| `carbon_intensity` | numeric | Carbon emissions normalised by company revenue (tCO2e per $M revenue) |
| `carbon_risk_category` | string | Carbon risk category label: Low / Medium / High / Severe |
| `carbon_operations_risk_score` | numeric | ESG risk component attributable to the company's own operational activities |
| `carbon_products_risk_score` | numeric | ESG risk component attributable to the company's products and services |
| `product_involvement_flags` | list of strings | List of product involvement categories flagged (e.g., tobacco, weapons, gambling, fossil fuels); empty list if none |
| `board_gender_diversity_pct` | numeric (%) | Percentage of female directors on the company's board |
| `un_global_compact_violations_flag` | boolean | Flag indicating whether the company has been identified as violating UN Global Compact principles |
| `controversial_weapons_flag` | boolean | Flag indicating any involvement in controversial weapons (cluster munitions, anti-personnel mines, biological/chemical/nuclear weapons) |
| `esg_controversy_narrative` | string (qualitative) | Analyst narrative summarising recent ESG controversies, including severity and financial materiality assessment |
| `esg_coverage_date` | date | Date of the most recent ESG data update; used to assess whether coverage is current or stale |
