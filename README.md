# AI Investment Research Skills Repository

This repository demonstrates a provider-agnostic AI skills architecture for investment research workflows.

It is designed to show how domain-specific skills can plug into:
- any orchestrator (agent framework, workflow engine, chat orchestrator)
- any MCP server (Morningstar MCP, FactSet MCP, internal MCP servers)

## Why This Repository Is Distinctive

1. Skill-first architecture
- Research logic is isolated in SKILL.md files.
- Data requirements are isolated in data-contract.md files.
- Provider mappings are isolated in providers files.

2. True provider abstraction
- Skills use semantic field concepts, not vendor-specific IDs.
- The same skill can run on different providers by swapping adapters.

3. Multi-workflow coverage
- Equity research workflows
- Manager research workflows
- Portfolio research workflows

4. Public-safe design
- Proprietary provider mappings are excluded from public source.
- Public templates allow licensed users to map their own providers.

## Repository Structure

- equity-research-skills: 12 equity-focused skills
- manager-research-skills: 44 manager and due-diligence skills
- portfolio-research-skills: 19 portfolio analytics/optimization/simulation skills

Total skills: 75

## Architecture At A Glance

```mermaid
flowchart LR
	A[Orchestrator or Agent Runtime] --> B[Skill: SKILL.md]
	B --> C[Semantic Concepts]
	C --> D[data-contract.md]
	C --> E[providers/TEMPLATE.md]
	E --> F[Provider Adapter<br/>Morningstar MCP / FactSet MCP / Internal MCP]
	F --> G[Tool Calls and Data Retrieval]
	G --> H[Structured Analysis Output]
```

## Morningstar MCP Connectivity

Workspace MCP configuration is included at:
- .vscode/mcp.json

Configured endpoint:
- https://mcp.morningstar.com/mcp

A live tool validation log is available in:
- TEST_OUTPUTS_MORNINGSTAR_MCP.md

## Quality And Uniqueness Evaluation

A full audit with measurable quality and uniqueness indicators is available in:
- REPO_EVALUATION.md

## Demo Prompt Pack

A ready-to-use demo prompt set for public walkthroughs is available in:
- DEMO_PROMPTS.md

## Governance and Trust Signals

- License: MIT (see LICENSE)
- Contribution guide: CONTRIBUTING.md
- Security policy: SECURITY.md
- Code ownership: CODEOWNERS
- Changelog: CHANGELOG.md
- PR template and issue templates in .github/

Automated quality gate:
- Structure validation for skill folders
- Markdown linting
- Secret scanning (gitleaks)

## Public Release Checklist

A practical pre-public checklist is available in:
- PUBLIC_RELEASE_CHECKLIST.md

## Who This Is For

- Investment research teams building AI copilots
- Platform teams implementing MCP-based provider routing
- Research SMEs designing reproducible analysis playbooks

## Suggested Demo Flow

1. Resolve security/fund identifiers with MCP lookup.
2. Run 2-3 skills from different libraries on the same entity.
3. Show consistent, structured outputs from each skill.
4. Swap provider adapter and rerun without changing skill logic.

## Important Note

This repository is a skills framework and demonstration of workflow design. Use of any specific data provider requires your organization to have a valid license for that provider.
