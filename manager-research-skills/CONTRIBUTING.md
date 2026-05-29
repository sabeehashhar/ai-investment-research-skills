# Contributing: Adding a New Data Provider

This guide explains how to add support for a new data provider (e.g., Bloomberg, FactSet, Refinitiv) to any skill in this repository. The three-layer architecture means you only ever need to create a new file in a skill's `providers/` directory — the skill logic in `SKILL.md` never changes.

---

## How the Provider Layer Works

Each skill directory contains:

```
skill-name/
├── SKILL.md              # Provider-agnostic instructions
├── data-contract.md      # Abstract concept definitions
└── providers/
    ├── TEMPLATE.md       # Blank adapter template — start here
    └── your-provider.md  # Your new adapter (what you're creating)
```

> **Note on pre-built adapters:** Provider adapter files for licensed data vendors (such as Morningstar Direct) are not included in this public repository as they contain vendor-specific field IDs that may be subject to data licensing terms. If your organisation has an existing adapter, place it here as `providers/[vendor-name].md`.

`SKILL.md` references concepts by their abstract names (e.g., `expense_ratio_prospectus`). The agent reads your provider mapping file at runtime to know which field, endpoint, or query to use for each concept.

---

## Step-by-Step: Creating a Provider Adapter

### Step 1 — Read the data contract

Open `data-contract.md` for the skill you are mapping. This file defines every concept the skill requires, its type, and a plain-language description. These are the concepts you need to map.

Example entry from `due-diligence-cost-and-value/data-contract.md`:
```
| expense_ratio_prospectus | decimal | Most recently filed prospectus net expense ratio (annualized, %) |
```

### Step 2 — Create your adapter file

Copy the template:
```
cp skill-name/providers/TEMPLATE.md skill-name/providers/[your-provider-name].md
```

Use lowercase hyphenated names: `bloomberg.md`, `factset.md`, `refinitiv.md`, `lseg.md`.

A canonical copy of the template also lives at `providers/TEMPLATE.md` in the repo root.

### Step 3 — Fill in the mapping table

Your adapter file must contain a mapping table with the following columns:

```markdown
# [Provider Name] — [Skill Name] Provider Mapping

| Concept | Provider Field / ID | Tool / Endpoint | Notes |
|---|---|---|---|
| expense_ratio_prospectus | EQY_FUND_NET_EXPENSE_RATIO | BDH() / BLPAPI | Use latest point-in-time value |
| expense_ratio_annual_report | UNSUPPORTED | — | Not available in Bloomberg fund data |
```

### Required columns

| Column | Description |
|---|---|
| `Concept` | Exact concept name from `data-contract.md` (copy verbatim, no changes) |
| `Provider Field / ID` | The provider's native field name, code, or datapoint ID |
| `Tool / Endpoint` | The MCP tool name, API endpoint, function, or formula to use |
| `Notes` | Any caveats: lag, restatement policy, units, frequency, known gaps |

### Step 4 — Mark unsupported concepts

If your provider does not support a concept, use the exact string `UNSUPPORTED` in the `Provider Field / ID` column and leave `Tool / Endpoint` as `—`. Add an explanatory note if possible.

```markdown
| securities_lending_program | UNSUPPORTED | — | Bloomberg does not expose ETF lending program details in structured form |
```

Do not omit rows for unsupported concepts — the skill needs to know the field is intentionally absent, not accidentally forgotten.

### Step 5 — Add a header block

Every provider file must begin with a standard header:

```markdown
# [Provider Name] — [Skill Name] Provider Mapping

**Provider:** [Provider Name]
**Skill:** [Skill Name]
**Data contract version:** [e.g., v1.0]
**Last updated:** [YYYY-MM-DD]
**Maintainer:** [your name or org]

## Coverage Summary
X of Y concepts supported. Unsupported: [list concept names].
```

### Step 6 — Document retrieval patterns

After the mapping table, add a **Retrieval Notes** section explaining any non-obvious patterns:

- Authentication or subscription tier requirements
- Field naming conventions (e.g., does the provider use tickers vs. ISINs vs. SEDOLs as keys?)
- Rate limits or batch size constraints
- Whether the provider returns point-in-time or as-reported data
- How to handle missing or stale values

Example:
```markdown
## Retrieval Notes

- Bloomberg requires a valid BDP/BDH subscription with fund data entitlements.
- All fund fields use ISIN as the primary identifier. Use `ID_ISIN` override if passing a ticker.
- `EQY_FUND_EXPENSE_RATIO` lags by ~90 days after fund fiscal year end.
- For time-series data, use BDH() with `periodicityAdjustment=ACTUAL`.
```

---

## Versioning the Data Contract

Each `data-contract.md` carries a version number in its header (e.g., `v1.0`). Provider mapping files reference this version in their header block.

### When to increment the version

| Change Type | Version Bump | Action Required |
|---|---|---|
| New concept added to the contract | Minor (v1.0 → v1.1) | All existing provider files must add a row (mark `UNSUPPORTED` if needed) |
| Existing concept renamed | Minor (v1.0 → v1.1) | Update all provider files to use the new name |
| Concept removed from the contract | Minor (v1.0 → v1.1) | Remove the row from all provider files |
| Breaking change to concept semantics | Major (v1.0 → v2.0) | Notify all maintainers; re-validate all provider files |

### How to update an existing provider file for a contract version bump

1. Open the skill's `data-contract.md` and identify what changed between versions.
2. Open your provider file and update the `Data contract version:` header.
3. Add, rename, or remove rows to match the new contract.
4. If a newly added concept is unsupported by your provider, mark it `UNSUPPORTED`.

---

## File Naming Conventions

| Provider | File Name |
|---|---|
| Morningstar | `morningstar.md` |
| Bloomberg | `bloomberg.md` |
| FactSet | `factset.md` |
| Refinitiv / LSEG | `lseg.md` |
| YCharts | `ycharts.md` |
| Custom / internal | `[org-name].md` |

---

## Checklist Before Submitting

- [ ] File is named `providers/[provider-name].md` in the correct skill directory
- [ ] Header block is complete (provider, skill, data contract version, date, maintainer)
- [ ] Every concept from `data-contract.md` has a row (no rows silently omitted)
- [ ] Unsupported concepts are explicitly marked `UNSUPPORTED`
- [ ] Retrieval Notes section documents any non-obvious patterns
- [ ] Coverage summary in the header is accurate
- [ ] Data contract version in the header matches the skill's current `data-contract.md`

---

## Questions and Issues

If a concept in `data-contract.md` is ambiguous or you are unsure of the correct provider mapping, open an issue in this repository describing the concept and the provider's available alternatives. Do not guess — a wrong mapping silently corrupts skill output.
