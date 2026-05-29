# Contributing to Portfolio Research Skills

Thank you for contributing to the `portfolio-research-skills` library. Please read this guide carefully before adding or modifying skills.

---

## 4-Layer Architecture

Every skill in this library follows a strict 4-layer structure:

```
skill-name/
├── SKILL.md               # Workflow instructions for the agent (provider-agnostic)
├── data-contract.md       # Input/output JSON schema
├── scripts/
│   └── run_[skill].py     # Self-contained Python script; prints JSON to stdout
└── providers/
    └── TEMPLATE.md        # Public provider mapping template
```

### Layer 1: `SKILL.md`
- Describes the step-by-step workflow the agent should follow.
- Must be **provider-agnostic**: no Morningstar field IDs, no Direct-specific terminology.
- Should reference `_providers-internal/morningstar/` for Morningstar-specific field mappings.
- Include: purpose, inputs, numbered workflow steps, output descriptions, chart description, narrative guidance.

### Layer 2: `data-contract.md`
- Defines the JSON schema for inputs and outputs.
- All field names must be snake_case.
- Include: field name, type, required/optional, default value, description.
- No provider-specific IDs here — use semantic names (e.g., `moat_rating` not `LT181`).

### Layer 3: `scripts/run_[skill].py`
- A complete, runnable Python script.
- Accepts inputs via `argparse` command-line arguments.
- Prints a single JSON object to stdout.
- Writes errors to stderr (never to stdout) in `{"error": "..."}` format.
- Must be self-contained: no imports from other skills or internal packages.
- Must handle missing data gracefully (skip tickers with no price history, warn via stderr).

### Layer 4: `providers/TEMPLATE.md`
- A generic mapping template showing **concepts** only.
- **CRITICAL: Must contain zero Morningstar field IDs** (e.g., no `LT181`, `OS603`, `RR01Y`).
- Intended to be copied and filled in by the implementer.

---

## IP Safety Rules

### The Golden Rule
> Morningstar field IDs and Direct-specific data point codes **MUST NEVER** appear in the public `providers/` folder or in any file that is committed to git.

### Where Morningstar Field IDs Go
All Morningstar-specific mappings live in:
```
_providers-internal/morningstar/[skill-name].md
```

This directory is listed in `.gitignore` and will never be committed.

### Checklist Before Committing
- [ ] `providers/TEMPLATE.md` contains no strings matching the pattern `[A-Z]{2,5}[0-9]{1,4}[A-Z]?` (Morningstar field ID format)
- [ ] `_providers-internal/` is in `.gitignore`
- [ ] No Direct field IDs appear in `SKILL.md` or `data-contract.md`
- [ ] Scripts use semantic variable names, not raw field codes

---

## Adding a New Skill

1. **Choose the right folder** — place the skill under the most appropriate category folder (`portfolio-analytics/`, `portfolio-optimization/`, `factor-analysis/`, `portfolio-simulation/`, `tactical-allocation/`).

2. **Create the directory structure**:
   ```bash
   mkdir -p [category]/[skill-name]/scripts
   mkdir -p [category]/[skill-name]/providers
   mkdir -p _providers-internal/morningstar/  # if not already present
   ```

3. **Write `SKILL.md`** — describe the workflow in numbered steps. Reference `_providers-internal/morningstar/` for any Morningstar-specific lookups.

4. **Write `data-contract.md`** — define all inputs and outputs with types and descriptions.

5. **Write `scripts/run_[skill].py`** — implement the analytics. Use yfinance, FRED, and/or French Data Library as appropriate. For Morningstar data, output a placeholder JSON and note that the agent should call MCP tools directly.

6. **Write `providers/TEMPLATE.md`** — copy the root-level `providers/TEMPLATE.md` and fill in the concept column only. Leave the Provider Field column blank or with a placeholder.

7. **Write `_providers-internal/morningstar/[skill-name].md`** — fill in the actual Morningstar field IDs, MCP tool names, and retrieval notes. This file stays local only.

8. **Update `README.md`** — add the skill to the Skills Index table under the correct folder.

9. **Test the script**:
   ```bash
   python [category]/[skill-name]/scripts/run_[skill].py --help
   python [category]/[skill-name]/scripts/run_[skill].py [args] | jq .
   ```

---

## Adding a New Data Provider

1. Create `providers/[provider-name]-TEMPLATE.md` in the skill folder (or at the root `providers/` level for shared templates).
2. Document: coverage, access method, rate limits, authentication, known gaps.
3. If the provider is proprietary (like Morningstar Direct), create the mapping file only in `_providers-internal/[provider-name]/`.
4. Update this guide with the new provider in the table below.

### Approved Public Data Providers

| Provider | Data Type | Access | Rate Limit |
|----------|-----------|--------|------------|
| yfinance | Equity price history | Python package | Unofficial; ~2k req/day |
| Kenneth French Data Library | Factor returns | HTTP download | None |
| FRED API | Macro/rates data | REST API + `fredapi` package | 120 req/min (free key) |

### Proprietary Providers (internal only)

| Provider | Data Type | Access | Location |
|----------|-----------|--------|----------|
| Morningstar Direct MCP | Moat, fair value, star rating, ESG | MCP tool calls | `_providers-internal/morningstar/` |

---

## Code Style

- Python 3.10+
- Use `argparse` for CLI arguments (not `sys.argv` directly)
- Format with `black` if available
- All numeric outputs should be rounded to 4 decimal places in JSON
- Dates in ISO format: `YYYY-MM-DD`
- Return `null` (JSON) for missing/unavailable fields, not `NaN`

---

## Questions

Raise issues in the internal repository or contact the Quantitative Research team.
