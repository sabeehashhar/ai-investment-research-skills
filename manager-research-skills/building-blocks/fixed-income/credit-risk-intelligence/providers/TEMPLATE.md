# [Provider Name] — [Skill Name] Provider Mapping

**Provider:** [e.g. Morningstar Direct / Bloomberg / FactSet / Refinitiv]
**Skill:** [Skill name matching the parent folder]
**Data contract version:** v1.0
**Last updated:** YYYY-MM-DD
**Maintainer:** [team or contact]

## Coverage Summary
[1–2 sentences describing overall coverage: how many of the data-contract concepts are directly
supported as structured fields vs. requiring qualitative research, manual retrieval, or computation.
Example: "12 of 18 concepts directly supported via structured fields; 6 require holdings-level
derivation or direct manager inquiry."]

---

## Mapping Table

Map every concept in `data-contract.md` to a specific field ID, endpoint, or tool in this provider.
Use `UNSUPPORTED` when no equivalent exists — never silently skip a concept.

| Concept | Provider Field / ID | Tool / Endpoint | Notes |
|---|---|---|---|
| `concept_name_from_data_contract` | FIELD_ID or UNSUPPORTED | tool-name or — | Brief note: what the field returns, any caveats, computation required |
| `another_concept` | FIELD_ID | tool-name | Notes |

**Conventions:**
- Use `UNSUPPORTED` (not blank) when a concept has no structured equivalent.
- If a concept requires computation (e.g., derived from two fields), describe the formula in Notes.
- If a concept requires qualitative research (analyst reports, prospectus), name the tool and search terms.
- If a field is available but returns a different unit or scale than the data contract expects, document the conversion.

---

## Retrieval Notes

[Provider-specific instructions for the agent:]

- **Authentication / access tier:** note any license tiers required for specific fields
- **ID resolution:** how to resolve the fund ticker to this provider's internal ID (if applicable)
- **Batch vs. single fetch:** whether fields can be fetched in one call or require separate requests
- **Known gotchas:** fields that are null for certain fund types (ETF vs. open-end, equity vs. fixed income), fields that behave differently for non-US funds, fields with known data quality issues
- **Preferred fetch sequence:** recommended order of tool calls for efficiency

---

## Provider-Specificity Notes

[Flag any concepts in this skill that map to proprietary or provider-specific constructs — so that
adapters for other providers know what to substitute. Example: if this skill uses a quality-rating
framework that is proprietary to this provider, describe what an equivalent from another provider
would look like.]

---

## Adding a New Provider

To add a second provider mapping for this skill:
1. Copy this file to `providers/[provider-name].md`
2. Fill in the Mapping Table using that provider's field IDs and tools
3. Update the Coverage Summary
4. Add a row to the skill registry in `README.md` under Provider Support

See `CONTRIBUTING.md` at the repo root for full instructions.
