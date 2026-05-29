# Field Registry — Master Data Concept Reference

This file is the canonical reference for all data concepts used across skills in this repository. Every concept referenced in any `SKILL.md` or `data-contract.md` must have an entry here.

**Columns:**
- **Concept Name** — the `snake_case` identifier used in all skill and contract files
- **Type** — data type (`string`, `decimal`, `integer`, `boolean`, `date`, `list`, `qualitative`)
- **Description** — plain-language definition
- **Used In Skills** — which skills reference this concept
- **Morningstar ID** — Morningstar datapoint ID (or tool if qualitative)
- **Bloomberg Equivalent** — Bloomberg field name (TBD = not yet mapped)
- **FactSet Equivalent** — FactSet field (TBD = not yet mapped)

---

## Fund Identity & Classification

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `fund_name` | string | Full legal name of the fund | All | OF001 | FUND_NAME | TBD |
| `fund_ticker` | string | Exchange ticker symbol for the fund | All | — (input) | TICKER | TBD |
| `fund_id` | string | Provider-internal unique investment identifier | All | investment_id (lookup) | ISIN / FIGI | TBD |
| `category_name` | string | Morningstar or peer-group category label | Most | GF001 | FUND_CATEGORY | TBD |
| `is_index_fund` | boolean | Whether the fund is a passive index-tracking vehicle | due-diligence-orchestrator, due-diligence-index-construction | OF00C | FUND_IS_INDEX | TBD |
| `asset_class` | string | Broad asset class: equity, fixed income, multi-asset, alternatives | due-diligence-orchestrator | GA001 | FUND_ASSET_CLASS | TBD |
| `inception_date` | date | Date the fund was launched / first available for investment | due-diligence-provider-assessment | OS00F | FUND_INCEPTION_DT | TBD |
| `fund_closure_date` | date | Date the fund was closed or liquidated (null if still active) | due-diligence-provider-assessment | OS10B | TBD | TBD |
| `style_box` | string | Morningstar Style Box placement (e.g., Large Value, Mid Blend) | portfolio-construction-intelligence | SA001 | FUND_STYLE_BOX | TBD |

---

## Firm & Branding

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `firm_name` | string | Legal name of the fund management company | due-diligence-provider-assessment, firm-intelligence | OF006 | FUND_MGMT_COMPANY | TBD |
| `firm_id` | string | Provider-internal identifier for the fund firm | due-diligence-provider-assessment | LF006 | TBD | TBD |
| `branding_name` | string | Commercial / marketing brand name for the fund family | due-diligence-provider-assessment | FC001 | TBD | TBD |
| `branding_id` | string | Provider-internal identifier for the brand entity | due-diligence-provider-assessment | SR001 | TBD | TBD |
| `firm_pillar_score` | string | Morningstar qualitative Firm Pillar rating (High/Above Average/Average/Below Average/Low) | due-diligence-provider-assessment, firm-intelligence | MMR1S | TBD | TBD |

---

## AUM & Flows

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `fund_size_monthly` | decimal | Fund net assets (AUM) as reported monthly, USD millions | due-diligence-liquidity-and-trading, due-diligence-provider-assessment, operations-and-flows-intelligence | NH003 | FUND_TOTAL_ASSETS | TBD |
| `fund_size_daily` | decimal | Fund net assets (AUM) as reported daily, USD millions | due-diligence-liquidity-and-trading | NH006 | FUND_TOTAL_ASSETS | TBD |
| `fund_size_surveyed` | decimal | Fund net assets as self-reported by the manager in surveys | operations-and-flows-intelligence | NH002 | TBD | TBD |
| `aum` | decimal | General AUM reference (context-dependent; prefer fund_size_monthly for precision) | Most | NH003 | FUND_TOTAL_ASSETS | TBD |
| `net_flows_1yr` | decimal | Net investor flows over the trailing 12 months, USD millions | operations-and-flows-intelligence | HS320 | TBD | TBD |
| `net_flows_3yr` | decimal | Net investor flows over the trailing 3 years, USD millions | operations-and-flows-intelligence | HS321 | TBD | TBD |
| `net_flows_5yr` | decimal | Net investor flows over the trailing 5 years, USD millions | operations-and-flows-intelligence | HS322 | TBD | TBD |
| `firm_total_aum` | decimal | Total AUM managed by the parent firm across all vehicles, USD millions | due-diligence-provider-assessment | NH003 (aggregated) | TBD | TBD |

---

## Costs & Fees

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `expense_ratio_prospectus` | decimal | Net expense ratio as filed in the most recent prospectus (annualized, %) | due-diligence-cost-and-value | ZZ007 | FUND_EXPENSE_RATIO | TBD |
| `expense_ratio_annual_report` | decimal | Net expense ratio as reported in the most recent annual report (%) | due-diligence-cost-and-value | OS00M | TBD | TBD |
| `expense_ratio_timeseries` | list | Historical expense ratio values over time | due-diligence-cost-and-value | HO002 | TBD | TBD |
| `category_avg_expense_ratio` | decimal | Average expense ratio for the fund's Morningstar peer group category | due-diligence-cost-and-value | TBD | TBD | TBD |
| `turnover_ratio` | decimal | Annual portfolio turnover as a percentage of average net assets | due-diligence-rebalancing-costs | OS03S | FUND_TURNOVER | TBD |

---

## Trading & Liquidity

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `daily_trading_volume` | decimal | Average daily trading volume in shares or USD (ETFs: secondary market) | due-diligence-cost-and-value, due-diligence-liquidity-and-trading | OS06W | PX_VOLUME | TBD |
| `average_spread` | decimal | Time-weighted average bid-ask spread as a percentage of price | due-diligence-cost-and-value, due-diligence-liquidity-and-trading | AB0A2 | TBD | TBD |

---

## Returns & Performance

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `trailing_return_1yr` | decimal | Total return over the trailing 12 months (%) | performance-attribution-intelligence, stress-period-intelligence | RR001 | FUND_RETURN_1YR | TBD |
| `trailing_return_3yr` | decimal | Annualized total return over the trailing 3 years (%) | performance-attribution-intelligence | RR003 | FUND_RETURN_3YR | TBD |
| `trailing_return_5yr` | decimal | Annualized total return over the trailing 5 years (%) | performance-attribution-intelligence | RR005 | FUND_RETURN_5YR | TBD |
| `calendar_year_return` | list | Annual total return for each calendar year (%) | performance-attribution-intelligence, stress-period-intelligence | RR011–RR020 | TBD | TBD |
| `rolling_return` | list | Rolling period returns (e.g., 12-month rolling windows) computed over history | performance-attribution-intelligence, benchmark-fit-intelligence | Computed | TBD | TBD |
| `up_capture` | decimal | Up-market capture ratio vs. benchmark (%) | trading-skill-analyzer, benchmark-fit-intelligence | RR013U | FUND_UP_CAPTURE | TBD |
| `down_capture` | decimal | Down-market capture ratio vs. benchmark (%) | trading-skill-analyzer, benchmark-fit-intelligence | RR013D | FUND_DOWN_CAPTURE | TBD |
| `alpha_1yr` | decimal | Jensen's alpha vs. primary benchmark over 1 year | due-diligence-cost-and-value | RR002 | FUND_ALPHA_1YR | TBD |
| `alpha_5yr` | decimal | Jensen's alpha vs. primary benchmark over 5 years | due-diligence-cost-and-value | RR004 | FUND_ALPHA_5YR | TBD |

---

## Risk & Statistics

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `tracking_error_3yr` | decimal | Annualized standard deviation of return differences vs. benchmark, 3-year (%) | due-diligence-implementation-quality, due-diligence-rebalancing-costs | RR141 | FUND_TRACKING_ERROR_3YR | TBD |
| `tracking_error_5yr` | decimal | Annualized standard deviation of return differences vs. benchmark, 5-year (%) | due-diligence-implementation-quality | RR142 | FUND_TRACKING_ERROR_5YR | TBD |
| `tracking_error_timeseries` | list | Historical tracking error values over rolling windows | due-diligence-rebalancing-costs | Computed from returns | TBD | TBD |
| `beta_3yr` | decimal | Fund beta relative to primary benchmark, 3-year | benchmark-fit-intelligence | RR00L | FUND_BETA_3YR | TBD |
| `beta_5yr` | decimal | Fund beta relative to primary benchmark, 5-year | benchmark-fit-intelligence | RR00M | FUND_BETA_5YR | TBD |
| `sharpe_ratio` | decimal | Risk-adjusted return (excess return per unit of standard deviation) | trading-skill-analyzer | RR011S | FUND_SHARPE_RATIO | TBD |
| `info_ratio` | decimal | Information ratio: active return divided by tracking error | trading-skill-analyzer | RR013I | FUND_INFO_RATIO | TBD |
| `std_deviation` | decimal | Annualized standard deviation of monthly returns (%) | stress-period-intelligence | RR014 | FUND_STD_DEV | TBD |
| `active_share` | decimal | Percentage of portfolio holdings that differ from the benchmark (0–100%) | portfolio-construction-intelligence | HS022 | TBD | TBD |

---

## Portfolio Holdings & Composition

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `pct_assets_top10` | decimal | Percentage of fund assets held in the top 10 positions (%) | due-diligence-index-construction | HS07J | FUND_PCT_ASSETS_TOP10 | TBD |
| `num_holdings` | integer | Total number of distinct holdings in the portfolio | due-diligence-index-construction | HS199 | FUND_NUM_HOLDINGS | TBD |
| `equity_pct` | decimal | Percentage of fund assets in equities (%) | due-diligence-index-construction | HS511 | TBD | TBD |
| `fixed_income_pct` | decimal | Percentage of fund assets in fixed income (%) | due-diligence-index-construction, fixed-income-duration-intelligence | HS512 | TBD | TBD |
| `other_pct` | decimal | Percentage of fund assets in other / cash / derivatives (%) | due-diligence-index-construction | HS514 | TBD | TBD |
| `sector_allocation` | list | Percentage allocation to each GICS or Morningstar sector (%) | due-diligence-index-construction, portfolio-construction-intelligence | SA009 | TBD | TBD |
| `country_allocation` | list | Percentage allocation to each country or region (%) | due-diligence-index-construction | SA008 | TBD | TBD |
| `morningstar_sector` | string | Primary Morningstar sector classification for the fund | due-diligence-index-construction | LA03Z | TBD | TBD |
| `capital_gains_exposure` | decimal | Estimated unrealized capital gains as a percentage of NAV (%) | operations-and-flows-intelligence | TBD | TBD | TBD |

---

## Benchmark & Index

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `primary_benchmark` | string | Name or ID of the fund's primary stated benchmark index | due-diligence-cost-and-value, due-diligence-index-construction, due-diligence-liquidity-and-trading, due-diligence-index-provenance, benchmark-fit-intelligence | OF00L | FUND_BENCHMARK | TBD |
| `index_weighting` | string | Index weighting methodology: market-cap, equal, modified, factor-tilted, etc. | due-diligence-index-construction | SRA06 | TBD | TBD |
| `index_provider` | qualitative | Name of the third-party index provider (MSCI, S&P, Russell, Bloomberg, ICE, proprietary) | due-diligence-index-provenance | morningstar-analyst-research-tool | TBD | TBD |
| `index_inception_date` | qualitative | Date the underlying index was first calculated (live, not back-tested) | due-diligence-index-provenance | morningstar-analyst-research-tool | TBD | TBD |
| `index_live_history_years` | qualitative | Number of years of live (non-back-tested) index history | due-diligence-index-provenance | morningstar-analyst-research-tool | TBD | TBD |
| `index_backtested_flag` | qualitative | Whether the index has a significant portion of back-tested (simulated) history | due-diligence-index-provenance | morningstar-analyst-research-tool | TBD | TBD |
| `firm_index_provider_relationship` | qualitative | Qualitative description of firm's relationship with its index providers | due-diligence-index-provenance | morningstar-analyst-research-tool | TBD | TBD |

---

## Manager & People

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `manager_name` | string | Name of the lead portfolio manager(s) | investment-team-intelligence, manager-tenure-analyzer | MN001 | TBD | TBD |
| `manager_start_date` | date | Date the current lead portfolio manager assumed responsibility | investment-team-intelligence, manager-tenure-analyzer | MN002 | TBD | TBD |
| `longest_manager_tenure` | decimal | Tenure in years of the longest-serving current portfolio manager | due-diligence-provider-assessment, manager-tenure-analyzer | OF00F | TBD | TBD |
| `avg_manager_tenure_months` | decimal | Average tenure in months across all current portfolio managers | due-diligence-provider-assessment | OS808 | TBD | TBD |
| `firm_manager_tenure_distribution` | list | Distribution of AUM managed by tenure cohort (e.g., <3yr, 3–7yr, >7yr) | due-diligence-provider-assessment | GF055–GF060 | TBD | TBD |

---

## Analyst Ratings & Qualitative Research

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `star_rating` | integer | Morningstar Star Rating (1–5 stars, risk-adjusted trailing returns) | fund-rating-assembler | GR001 | TBD | TBD |
| `medalist_rating` | string | Morningstar Fund rating forward-looking rating: Gold / Silver / Bronze / Neutral / Negative | fund-rating-assembler, manager-research-agent | GMR01 | TBD | TBD |
| `analyst_research_narrative` | qualitative | Full text of analyst research report or notes | due-diligence-securities-lending, due-diligence-rebalancing-costs, due-diligence-liquidity-and-trading, due-diligence-index-provenance | morningstar-analyst-research-tool | TBD | TBD |
| `economic_moat` | string | Morningstar Economic Moat rating: Wide / Narrow / None (equity holdings context) | equity-portfolio-narrative-intelligence | TBD | TBD | TBD |
| `fair_value_estimate` | decimal | Morningstar analyst fair value estimate per share (equities) | equity-portfolio-narrative-intelligence | TBD | TBD | TBD |
| `price_to_fair_value` | decimal | Current price divided by fair value estimate (equities) | equity-portfolio-narrative-intelligence | TBD | TBD | TBD |

---

## Securities Lending (Qualitative)

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `securities_lending_program` | qualitative | Whether the fund lends securities and a description of the program | due-diligence-securities-lending | morningstar-analyst-research-tool | UNSUPPORTED | UNSUPPORTED |
| `collateral_type` | qualitative | Type of collateral accepted: cash, government securities, overcollateralized % | due-diligence-securities-lending | morningstar-analyst-research-tool | UNSUPPORTED | UNSUPPORTED |
| `revenue_sharing_pct` | qualitative | Percentage of securities lending revenue returned to fund investors | due-diligence-securities-lending | morningstar-analyst-research-tool | UNSUPPORTED | UNSUPPORTED |
| `lending_counterparty_risk` | qualitative | Description of counterparty limits, indemnification, and risk controls | due-diligence-securities-lending | morningstar-analyst-research-tool | UNSUPPORTED | UNSUPPORTED |

---

## Rebalancing & Replication (Qualitative)

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `replication_method` | qualitative | How the fund replicates the index: full replication / sampling / synthetic | due-diligence-rebalancing-costs | morningstar-analyst-research-tool | TBD | TBD |
| `reconstitution_frequency` | qualitative | How often the index reconstitutes: annual, semi-annual, quarterly, monthly | due-diligence-rebalancing-costs | morningstar-analyst-research-tool | TBD | TBD |

---

## Fixed Income Specific

| Concept Name | Type | Description | Used In Skills | Morningstar ID | Bloomberg Equivalent | FactSet Equivalent |
|---|---|---|---|---|---|---|
| `duration` | decimal | Effective duration of the fixed income portfolio in years | fixed-income-duration-intelligence | HS021 | FUND_DURATION | TBD |
| `credit_quality` | list | Distribution of portfolio by credit rating bucket (AAA, AA, A, BBB, HY, NR) | credit-risk-intelligence | HS028 | TBD | TBD |

---

*Last updated: 2026-05-28. Bloomberg and FactSet columns are placeholders pending provider adapter development — see CONTRIBUTING.md.*
