# Portfolio Research Skills

A library of 19 skills for portfolio analysis, optimization, factor analysis, simulation, and tactical allocation. Inspired by Portfolio Visualizer, enhanced with Morningstar proprietary data overlays for quality, moat, and valuation context.

---

## Overview

This library provides a composable set of research skills that a Claude agent can invoke to perform institutional-grade portfolio analytics. Each skill is self-contained, provider-agnostic at the public layer, and designed to produce both structured JSON output and human-readable narrative summaries.

---

## Data Sources

| Source | What It Provides | Access Method |
|--------|-----------------|---------------|
| **yfinance** | Daily adjusted price history for equities and ETFs | Python package (`pip install yfinance`) |
| **Kenneth French Data Library** | Fama-French 3, 5, and momentum factor returns | HTTP download via `requests` |
| **FRED API** | Risk-free rate (3-month T-bill), CPI inflation series | REST API (`pip install fredapi`); key via `FRED_API_KEY` env var |
| **Morningstar MCP** | Moat ratings, fair value estimates, star ratings, ESG risk scores, analyst coverage | Morningstar Direct MCP tools — requires Direct access |

---

## Skills Index

### `portfolio-analytics/` (5 skills)
| Skill | Description |
|-------|-------------|
| `portfolio-backtest` | Backtest a multi-asset portfolio with rebalancing; outputs growth-of-$10k, CAGR, Sharpe, Sortino, max drawdown |
| `portfolio-risk-analytics` | Full risk profile: volatility, VaR, CVaR, drawdown analysis, beta, rolling vol |
| `portfolio-performance-attribution` | Brinson-Hood-Beebower attribution: allocation, selection, and interaction effects per holding |
| `asset-correlation-analysis` | Correlation matrix, rolling pairwise correlations, diversification assessment |
| `portfolio-holdings-quality` | Morningstar quality overlay: moat distribution, P/FV, star ratings, ESG risk scores |

### `portfolio-optimization/` (4 skills)
| Skill | Description |
|-------|-------------|
| `portfolio-optimizer` | Core multi-constraint portfolio optimization workflow for practical portfolio construction |
| `efficient-frontier-builder` | Efficient frontier generation and allocation trade-off visualization support |
| `black-litterman-model` | Black-Litterman model; incorporate analyst views into equilibrium-style weights |
| `rolling-optimization` | Time-windowed optimization to monitor allocation drift and rebalance implications |

### `factor-analysis/` (4 skills)
| Skill | Description |
|-------|-------------|
| `fama-french-regression` | FF3, FF5, and Carhart 4-factor regressions; alpha, beta, factor loadings, R² |
| `factor-exposure-matching` | Align portfolio exposures to a target factor profile with constraint-aware matching |
| `factor-risk-allocation` | Allocate active risk budget across selected factors and evaluate concentration |
| `principal-component-analysis` | PCA-based decomposition to identify dominant latent risk drivers |

### `portfolio-simulation/` (3 skills)
| Skill | Description |
|-------|-------------|
| `monte-carlo-simulation` | Monte Carlo retirement/wealth projection; parametric and historical bootstrap methods |
| `stress-testing` | Scenario analysis against historical crises (2008, COVID, dot-com, rising rates) |
| `sequence-of-returns-risk` | Sequence-of-returns analysis for decumulation; safe withdrawal rate simulations |

### `tactical-allocation/` (3 skills)
| Skill | Description |
|-------|-------------|
| `momentum-rotation-model` | Dual/absolute momentum rotation strategies; signal generation and backtest |
| `moving-average-model` | Moving-average trend overlay for tactical de-risking and re-entry logic |
| `volatility-targeting-model` | Volatility-targeted allocation scaling for drawdown and risk-budget control |

---

## Architecture

Each skill follows a 4-layer structure:

```
skill-name/
├── SKILL.md               # Workflow instructions (provider-agnostic)
├── data-contract.md       # Input/output JSON schema
├── scripts/
│   └── run_[skill].py     # Self-contained Python script; prints JSON to stdout
└── providers/
    └── TEMPLATE.md        # Public provider mapping template; NO Morningstar field IDs
```

Morningstar-specific field IDs live **only** in `_providers-internal/morningstar/` which is gitignored. See `CONTRIBUTING.md` for details.

---

## Python Dependencies

```
pandas>=2.0
numpy>=1.24
scipy>=1.10
statsmodels>=0.14
scikit-learn>=1.3
yfinance>=0.2.36
fredapi>=0.5
requests>=2.31
```

Install all:
```bash
pip install pandas numpy scipy statsmodels scikit-learn yfinance fredapi requests
```

---

## Quick Start

```python
# Example: run portfolio backtest from the command line
python portfolio-analytics/portfolio-backtest/scripts/run_portfolio_backtest.py \
  --tickers AAPL,MSFT,BND \
  --weights 0.4,0.4,0.2 \
  --start 2018-01-01 \
  --end 2023-12-31 \
  --rebalance monthly \
  --benchmark SPY
```

Output is JSON printed to stdout — pipe to `jq` for pretty-printing.

---

## License

Use the repository root LICENSE file to determine usage rights.
