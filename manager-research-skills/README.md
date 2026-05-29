# manager-research-skills

A library of AI agent skills for investment manager research workflows. These skills are designed to be **MCP-agnostic** — they work with any data provider that exposes relevant financial data, not just Morningstar. Each skill is a structured, self-contained agent instruction set that any capable LLM agent can execute.

---

## Folder Structure

The repo is organized by **workflow first**, with asset-class building blocks kept separate:

```
manager-research-skills/
├── due-diligence/          # ETF Due Diligence workflow (13 skills)
├── fund-ratings-active/    # Active Fund Rating workflow (7 skills)
├── fund-ratings-passive/   # Passive Fund Rating workflow (9 skills)
├── building-blocks/        # Asset-class modules called by multiple workflows
│   ├── fixed-income/       # Fixed income analysis skills (7 skills)
│   └── multi-asset/        # Multi-asset & alternatives skills (3 skills)
└── utilities/              # Cross-cutting tools used across all workflows (5 skills)
```

**Why workflow-first?** Analysts enter the repo by asking "what am I trying to produce?" — a due diligence report, a fund rating brief for an active fund, or a fund rating brief for a passive ETF. The top-level folders answer that question directly. Fixed income and multi-asset skills sit under `building-blocks/` because they serve as callable modules inside both the due diligence and fund rating workflows rather than being standalone workflows in their own right.

---

## Skill Architecture

Each skill follows a three-layer architecture that separates **what** is needed from **where** to get it:

```
skill-name/
├── SKILL.md              # Agent instructions — uses only generic semantic field names
├── data-contract.md      # Abstract table of every data concept the skill requires
└── providers/
    └── TEMPLATE.md       # Blank adapter template — copy and fill in for your data provider
```

**Layer 1 — `SKILL.md`**: The agent's operating instructions. References only generic concept names (e.g., `expense_ratio_prospectus`, `tracking_error_3yr`). Never contains provider-specific IDs or tool names. Any agent using any provider can follow these instructions.

**Layer 2 — `data-contract.md`**: A canonical table defining every data concept the skill uses — its type, description, and expected shape. This is the interface specification between the skill logic and the data layer.

**Layer 3 — `providers/[provider].md`**: The adapter layer. Maps each abstract concept to a specific provider's field ID, endpoint, or tool. To support a new data provider, copy `providers/TEMPLATE.md`, rename it to `providers/[your-provider].md`, and fill in the mapping table. The skill logic itself never changes.

A canonical blank template lives at `providers/TEMPLATE.md` in the repo root. Each skill's `providers/` folder contains its own copy as a starting point.

### Provider Adapters

Provider adapter files (e.g., `providers/morningstar.md`) map the abstract data concepts to specific field IDs and API endpoints for a licensed data vendor. They are **not included in this public repository** because:

- Vendor field IDs and API schemas may be covered by data licensing agreements
- You need a valid data license to use the endpoints regardless — the field IDs alone are not useful without access

If your organisation has a data license, you can build your own adapter by copying `providers/TEMPLATE.md` and filling in the mapping table for your provider. See `CONTRIBUTING.md` for instructions.

> **Pre-built adapters for Morningstar Direct** are maintained separately for licensed Morningstar clients. Contact your Morningstar relationship manager or refer to your internal tooling repo.

---

## Skill Registry

### ETF Due Diligence (`/due-diligence/`)

Investor-facing due diligence workflow. Output is a structured Q&A document suitable for institutional due diligence filings. Use when the question is "Should we use this ETF in our portfolio?"

| Skill Name | Description | Provider Support |
|---|---|---|
| `due-diligence-orchestrator` | Meta-skill: runs the full ETF due diligence workflow end-to-end, sequences sub-skills, and assembles a consolidated scorecard | Morningstar |
| `due-diligence-index-provenance` | Evaluates the index's history, credibility, and the provider relationship — flags back-tested-only indexes | Morningstar |
| `due-diligence-index-construction` | Assesses index methodology, weighting approach, concentration, and holdings diversification | Morningstar |
| `due-diligence-cost-and-value` | Total cost of ownership analysis: expense ratio, bid-ask spread, tracking difference, peer comparison | Morningstar |
| `due-diligence-implementation-quality` | Tracking error and tracking difference assessment — how faithfully the fund replicates its benchmark | Morningstar |
| `due-diligence-liquidity-and-trading` | Portfolio and share-class liquidity assessment: trading volume, bid-ask spread, market stress flags | Morningstar |
| `due-diligence-securities-lending` | Evaluates the ETF's securities lending program, collateralization, revenue sharing, and counterparty risk | Morningstar |
| `due-diligence-rebalancing-costs` | Replication method, turnover, reconstitution approach, and the cost impact of index rebalancing | Morningstar |
| `due-diligence-provider-assessment` | Organizational quality, manager tenure, fund lifecycle, and firm-level ETF experience rating | Morningstar |
| `due-diligence-portfolio-overlap` | Cross-portfolio holdings overlap analysis: identifies shared positions, weight-based overlap, and concentration risks vs. the investor's existing portfolio | Morningstar |
| `due-diligence-index-provider-relationship` | Evaluates the ETF provider's relationship with its benchmark index provider: tenure, benchmark change history, conflicts of interest, and index provider institutional depth | Morningstar |
| `due-diligence-trading-support` | Assesses the ETF provider's operational trading infrastructure: creation/redemption mechanism, authorized participant ecosystem, premium/discount behavior, and institutional trading services | Morningstar |
| `due-diligence-risk-management` | Evaluates the ETF provider's operational risk controls, error management, breach governance, fund administration independence, and custody structure | Morningstar |

### Active Fund Rating (`/fund-ratings-active/`)

Analyst-facing ratings workflow for active equity and multi-asset funds. Synthesizes five fund rating pillars (Investment Team, Process, Performance, Price, Firm) into a committee-ready brief. Use when the question is "What rating does this active fund deserve?"

| Skill Name | Description | Provider Support |
|---|---|---|
| `investment-team-intelligence` | Assesses investment team stability, manager tenure, depth of bench, and key-person risk | Morningstar |
| `firm-intelligence` | Evaluates firm culture, stewardship, fee philosophy, and alignment with investor interests | Morningstar |
| `performance-attribution-intelligence` | Decomposes performance into security selection, sector allocation, and factor exposures | Morningstar |
| `portfolio-construction-intelligence` | Examines portfolio concentration, active share, factor tilts, and style consistency | Morningstar |
| `stress-period-intelligence` | Analyzes fund behavior during market dislocations and drawdown episodes | Morningstar |
| `operations-and-flows-intelligence` | Reviews fund flows, AUM trajectory, vehicle structure, and operational risk signals | Morningstar |
| `moat-exposure-intelligence` | Evaluates the competitive quality distribution of the equity portfolio — wide/narrow/no moat breakdown, active weights vs. benchmark, and process consistency check | Morningstar |

### Passive Fund Rating (`/fund-ratings-passive/`)

Analyst-facing ratings workflow for index funds and ETFs. Passive ratings weight **Process** (index methodology) and **Price** (fees) most heavily; active management factors do not apply. Use when the question is "What rating does this passive fund deserve?"

| Skill Name | Description | Provider Support |
|---|---|---|
| `passive-fund-classifier` | Confirms passive status, determines fund type (plain-vanilla, factor/smart beta, ESG/SRI, thematic), and routes to the correct rating workflow | Morningstar |
| `passive-index-methodology` | Evaluates the underlying index: provider credibility, construction rules, weighting scheme, reconstitution frequency, and flags for conflicts of interest or excessive committee discretion | Morningstar |
| `passive-strategy-classifier` | Classifies the passive strategy across four dimensions — index type, exposure type, ESG approach, and factor tilt — and assigns an appropriate peer group | Morningstar |
| `passive-risk-analysis` | Assesses concentration risk, factor exposure, drawdown behavior, and volatility characteristics relative to the peer benchmark | Morningstar |
| `passive-implementation-quality` | Measures how faithfully the fund tracks its benchmark: tracking error, tracking difference (alpha as proxy), beta, R-squared, replication method, and securities lending | Morningstar |
| `passive-performance-review` | Evaluates long-term cost-adjusted returns vs. the peer benchmark; distinguishes factor-driven performance from pure implementation quality | Morningstar |
| `passive-investment-team-review` | Assesses the passive management team: indexing expertise, operational stability, oversight processes, and escalation procedures for corporate actions | Morningstar |
| `passive-fund-rating-assembler` | Synthesizes all passive pillar assessments into a committee-ready Fund Rating brief; applies passive-specific rating logic where Process and Price are the load-bearing pillars | Morningstar |
| `passive-currency-hedging-assessment` | Evaluates whether a passive fund employs currency hedging, the hedging methodology and cost, hedge effectiveness vs. realized FX returns, and residual currency exposure | Morningstar |

> **⚠️ Category Benchmark Caveat (Passive Skills):** Many data providers calculate tracking error, alpha, and R-squared vs. a **peer category index**, not a fund's primary prospectus benchmark. For broad market funds (e.g., VTI, SPY) the two are nearly identical and these metrics are reliable replication proxies. For concentrated or specialized funds (e.g., QQQ tracking the Nasdaq 100 within a broad large-cap growth category), the category diverges from the actual tracking index — causing tracking error to appear elevated (7%+) and R-squared to appear low (84%). This reflects a benchmark mismatch in the reporting methodology, **not a replication failure**. Always retrieve `primary_benchmark` and compare it to the category benchmark before interpreting these metrics.

### Fixed Income Building Blocks (`/building-blocks/fixed-income/`)

Asset-class-specific analysis modules for fixed income funds. Called from within the due diligence and Fund rating workflows, or used standalone for fixed income-focused reviews.

| Skill Name | Description | Provider Support |
|---|---|---|
| `fixed-income-duration-intelligence` | Duration positioning, rate sensitivity, and interest rate risk analysis | Morningstar |
| `credit-risk-intelligence` | Credit quality distribution, spread risk, high-yield vs. investment-grade tilt, and default risk | Morningstar |
| `securitized-strategy-intelligence` | MBS, ABS, CMBS exposure assessment, prepayment risk, and structured credit analysis | Morningstar |
| `muni-intelligence` | Municipal bond focus: state/sector concentration, AMT exposure, and tax efficiency analysis | Morningstar |
| `em-debt-intelligence` | Emerging market debt: sovereign vs. corporate, hard vs. local currency, country risk | Morningstar |
| `bank-loan-clo-intelligence` | Bank loan and CLO exposure analysis: composition, CLO tranche distribution, liquidity management (credit facilities, liquid buffers), and redemption risk | Morningstar |
| `high-yield-default-analysis` | High yield default exposure assessment: defaulted and distressed securities, recovery rates, time-to-exit, CCC cohort as forward default indicator | Morningstar |

### Multi-Asset & Alternatives Building Blocks (`/building-blocks/multi-asset/`)

Asset-class-specific analysis modules for multi-asset, target-date, and alternatives strategies. Used as building blocks within broader workflow reviews.

| Skill Name | Description | Provider Support |
|---|---|---|
| `target-date-intelligence` | Glide path analysis, equity/fixed income split by vintage, and fee competitiveness | Morningstar |
| `fund-of-funds-intelligence` | Underlying fund quality, fee layering, redundancy, and portfolio overlap analysis | Morningstar |
| `maalts-custom-benchmark-builder` | Constructs a blended custom benchmark for multi-asset or alternatives strategies | Morningstar |

### Utilities (`/utilities/`)

Cross-cutting tools used across all workflows. Not tied to a specific fund type or asset class.

| Skill Name | Description | Provider Support |
|---|---|---|
| `benchmark-fit-intelligence` | Tests whether the stated benchmark is a statistically appropriate fit for the fund's returns | Morningstar |
| `manager-tenure-analyzer` | Standardizes and interprets manager tenure data across single and multi-manager structures | Morningstar |
| `fund-rating-assembler` | Assembles individual pillar assessments into a complete Fund Rating brief | Morningstar |
| `trading-skill-analyzer` | Evaluates up/down capture, information ratio, and batting average to assess active trading skill | Morningstar |
| `vehicle-comparison-intelligence` | Compares ETF, mutual fund, and separate account vehicles for the same strategy on cost, tax, and liquidity | Morningstar |

---

## Quick Start

### Running a skill with Morningstar MCP tools

1. Identify the skill you need from the registry above.
2. Open `SKILL.md` for that skill — this contains the full agent instructions.
3. Open your provider adapter file (e.g., `providers/morningstar.md` from your internal repo) to get the field IDs and tool names for your data source.
4. Run the skill steps in sequence: resolve the fund identifier → fetch data → analyze → compose output.

### Example: running `due-diligence-cost-and-value` with a connected data provider

```
1. Load: due-diligence/due-diligence-cost-and-value/SKILL.md
2. Load: due-diligence/due-diligence-cost-and-value/providers/[your-provider].md
3. Agent resolves ticker → provider investment ID
4. Agent fetches: expense ratio, bid-ask spread, alpha, trading volume, benchmark
5. Agent runs cost stack analysis and outputs verdict
```

### Example: running the full passive fund rating workflow on an ETF

```
1. Load: fund-ratings-passive/passive-fund-classifier/SKILL.md          → confirm passive, get fund type
2. Load: fund-ratings-passive/passive-index-methodology/SKILL.md         → evaluate index design
3. Load: fund-ratings-passive/passive-strategy-classifier/SKILL.md       → classify strategy, assign peer group
4. Load: fund-ratings-passive/passive-risk-analysis/SKILL.md             → concentration, drawdown, volatility
5. Load: fund-ratings-passive/passive-implementation-quality/SKILL.md    → tracking error, TE, replication
6. Load: fund-ratings-passive/passive-performance-review/SKILL.md        → long-term cost-adjusted returns
7. Load: fund-ratings-passive/passive-investment-team-review/SKILL.md             → team quality, operational stability
8. Load: fund-ratings-passive/passive-fund-rating-assembler/SKILL.md     → synthesize → Fund Rating brief
```

### Example: running an active fund rating

```
1. Load: fund-ratings-active/investment-team-intelligence/SKILL.md         → team depth, tenure, key-person risk
2. Load: fund-ratings-active/portfolio-construction-intelligence/SKILL.md → active share, factor tilts
3. Load: fund-ratings-active/performance-attribution-intelligence/SKILL.md → attribution, rolling returns
4. Load: fund-ratings-active/operations-and-flows-intelligence/SKILL.md  → fees, flows, AUM
5. Load: fund-ratings-active/firm-intelligence/SKILL.md         → firm quality, stewardship
6. Load: utilities/fund-rating-assembler/SKILL.md                        → synthesize → Fund Rating brief
```

### Adding a new data provider

See [CONTRIBUTING.md](./CONTRIBUTING.md) for step-by-step instructions on mapping skills to a new provider's data schema.

---

## Repository Conventions

- All concept names in `SKILL.md` and `data-contract.md` use `snake_case`.
- Qualitative fields (sourced from analyst research narratives) are always explicitly labeled as `(qualitative)` in the data contract.
- When a field is unavailable from structured data, the skill explicitly instructs the agent to flag it as requiring direct provider inquiry — skills never silently skip missing data.
- Provider mapping files must include an `UNSUPPORTED` marker for any data-contract concept that has no equivalent in that provider's data model.

---

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md).

## Field Reference

See [field-registry.md](./field-registry.md) for a master table of all data concepts used across all skills, with provider mappings.
