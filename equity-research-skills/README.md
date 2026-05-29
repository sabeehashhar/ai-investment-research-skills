# equity-research-skills

A library of AI agent skills for equity research workflows. These skills are designed to be **provider-agnostic** — they work with any data provider that exposes relevant financial data, not just Morningstar. Each skill is a structured, self-contained agent instruction set that any capable LLM agent can execute.

---

## Folder Structure

The repo is organized by **analytical dimension first**, covering the core lenses an equity analyst applies when evaluating a stock:

```
equity-research-skills/
├── equity-valuation-intelligence/     # Fair value, margin of safety, multiples
├── equity-analyst-narrative/          # Investment thesis, bull/bear case, conviction
├── equity-moat-intelligence/          # Economic moat, sources, trend
├── equity-financial-quality-intelligence/  # Profitability, capital efficiency, balance sheet
├── equity-growth-intelligence/        # Historical growth, consensus estimates, revisions
└── equity-quant-signal-intelligence/  # Quantitative valuation, moat, and health signals
```

**Why dimension-first?** Equity analysts enter the repo by asking "what aspect of this stock am I evaluating?" — valuation, competitive position, earnings quality, or growth trajectory. The top-level folders answer that question directly. Skills are designed to be run individually or composed into a full equity research brief by an orchestrating agent.

---

## Skill Architecture

Each skill follows a three-layer architecture that separates **what** is needed from **where** to get it:

```
skill-name/
├── SKILL.md              # Agent instructions — uses only generic semantic concept names
├── data-contract.md      # Abstract table of every data concept the skill requires
└── providers/
    └── TEMPLATE.md       # Blank adapter template — copy and fill in for your data provider
```

**Layer 1 — `SKILL.md`**: The agent's operating instructions. References only generic concept names (e.g., `fair_value`, `economic_moat`, `roic_ttm`). Never contains provider-specific IDs or tool names. Any agent using any provider can follow these instructions.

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

### Equity Research Skills

Point-in-time analytical skills covering the core dimensions of single-stock equity research. Use these skills individually for focused analysis or compose them into a full equity brief via an orchestrating agent.

| Skill Name | Description | Provider Support |
|---|---|---|
| `equity-valuation-intelligence` | Fair value estimate, margin of safety, star rating, price-to-fair-value classification, and historical multiple comparison | Morningstar |
| `equity-analyst-narrative` | Retrieves and structures the analyst's qualitative investment thesis — bull case, bear case, key risks, conviction signals, and coverage staleness check | Morningstar |
| `equity-moat-intelligence` | Assesses economic moat rating, moat sources (cost advantage, network effect, intangible assets, switching costs, efficient scale), moat trend, and quant vs. analyst moat cross-check | Morningstar |
| `equity-financial-quality-intelligence` | Profitability margins, capital efficiency (ROIC, ROE, ROA), cash flow conversion quality, balance sheet leverage, and quantitative financial health score | Morningstar |
| `equity-growth-intelligence` | Historical EPS, revenue, and FCF growth trajectory; consensus estimates; earnings surprise history; revision trend; and dividend growth | Morningstar |
| `equity-quant-signal-intelligence` | Quantitative-model-derived view of valuation, moat, and financial health — useful for stocks outside analyst coverage or as a cross-check on analyst views | Morningstar |

---

## Quick Start

### Running a skill with a connected data provider

1. Identify the skill you need from the registry above.
2. Open `SKILL.md` for that skill — this contains the full agent instructions.
3. Open your provider adapter file (e.g., `providers/morningstar.md` from your internal repo) to get the field IDs and tool names for your data source.
4. Run the skill steps in sequence: resolve the stock identifier → fetch data → analyze → compose output.

### Example: running `equity-valuation-intelligence` on a stock

```
1. Load: equity-valuation-intelligence/SKILL.md
2. Load: equity-valuation-intelligence/providers/[your-provider].md
3. Agent resolves ticker → provider security ID
4. Agent fetches: fair_value, current_price, price_to_fair_value, star_rating, multiples
5. Agent computes margin of safety, classifies valuation, outputs structured verdict
```

### Example: composing a full equity research brief

```
1. Load: equity-valuation-intelligence/SKILL.md          → fair value, star rating, multiples
2. Load: equity-moat-intelligence/SKILL.md               → competitive moat, sources, trend
3. Load: equity-analyst-narrative/SKILL.md               → investment thesis, bull/bear case
4. Load: equity-financial-quality-intelligence/SKILL.md  → profitability, ROIC, balance sheet
5. Load: equity-growth-intelligence/SKILL.md             → growth trajectory, estimates, revisions
6. Load: equity-quant-signal-intelligence/SKILL.md       → quant cross-check on all dimensions
7. Orchestrating agent synthesizes all outputs → full equity research brief
```

### Adding a new data provider

See [CONTRIBUTING.md](./CONTRIBUTING.md) for step-by-step instructions on mapping skills to a new provider's data schema.

---

## Repository Conventions

- All concept names in `SKILL.md` and `data-contract.md` use `snake_case`.
- Qualitative fields (sourced from analyst research narratives) are always explicitly labeled as `qualitative` in the type column of `data-contract.md`.
- When a field is unavailable from structured data, the skill explicitly instructs the agent to flag it as requiring direct provider inquiry — skills never silently skip missing data.
- Provider mapping files must include an `UNSUPPORTED` marker for any data-contract concept that has no equivalent in that provider's data model.

---

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md).
