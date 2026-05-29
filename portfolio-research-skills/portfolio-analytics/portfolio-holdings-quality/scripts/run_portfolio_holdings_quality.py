#!/usr/bin/env python3
"""
run_portfolio_holdings_quality.py

Compute portfolio-level quality aggregate metrics from pre-fetched Morningstar data.
This script does NOT call Morningstar APIs directly — the agent fetches per-holding
quality data via MCP tools first, then passes the result to this script via --data.

For Morningstar field IDs and MCP tool call patterns, see:
    _providers-internal/morningstar/portfolio-holdings-quality.md

Prints a single JSON object to stdout. Errors go to stderr.

Usage:
    python run_portfolio_holdings_quality.py \
        --data '[{"ticker":"AAPL","weight":0.4,"moat_rating":"Wide","star_rating":4,"price_to_fv":0.92,"esg_risk_score":16.3,"esg_risk_category":"Low","has_coverage":true}, ...]'

If --data is omitted, the script outputs a placeholder with instructions for the agent.
"""

import argparse
import json
import sys


# ---------------------------------------------------------------------------
# Quality score components
# ---------------------------------------------------------------------------

def moat_to_score(moat: str | None) -> float | None:
    """Convert moat rating to a 0–1 score."""
    if moat is None:
        return None
    mapping = {"Wide": 1.0, "Narrow": 0.5, "None": 0.0}
    return mapping.get(moat)


def pfv_to_score(pfv: float | None) -> float | None:
    """Convert price-to-fair-value to a 0–1 valuation score."""
    if pfv is None:
        return None
    if pfv < 0.85:
        return 1.0
    elif pfv < 1.0:
        return 0.67
    elif pfv < 1.15:
        return 0.33
    else:
        return 0.0


def compute_holding_quality_score(
    moat_score: float | None,
    pfv_score: float | None,
    star_rating: int | None,
) -> float | None:
    """
    Compute per-holding composite quality score (0–100).
    Returns None if no quality data is available.
    """
    components = []
    if moat_score is not None:
        components.append(moat_score * 40)
    if pfv_score is not None:
        components.append(pfv_score * 30)
    if star_rating is not None:
        components.append((star_rating / 5.0) * 30)

    if not components:
        return None
    # Scale to 100 based on available components
    max_possible = (40 if moat_score is not None else 0) + \
                   (30 if pfv_score is not None else 0) + \
                   (30 if star_rating is not None else 0)
    if max_possible == 0:
        return None
    raw = sum(components)
    # Normalise to 0–100 relative to max_possible
    return round((raw / max_possible) * 100, 2)


# ---------------------------------------------------------------------------
# Aggregation
# ---------------------------------------------------------------------------

def compute_aggregates(holdings: list[dict]) -> dict:
    """Compute portfolio-level aggregate quality metrics."""

    covered = [h for h in holdings if h.get("has_coverage", False)]
    uncovered = [h for h in holdings if not h.get("has_coverage", False)]

    total_weight = sum(h.get("weight", 0.0) for h in holdings)
    covered_weight = sum(h.get("weight", 0.0) for h in covered)
    coverage_pct = covered_weight / total_weight if total_weight > 0 else 0.0

    # Moat distribution (over covered weight)
    wide_w = sum(h["weight"] for h in covered if h.get("moat_rating") == "Wide")
    narrow_w = sum(h["weight"] for h in covered if h.get("moat_rating") == "Narrow")
    none_w = sum(h["weight"] for h in covered if h.get("moat_rating") == "None")
    moat_total = wide_w + narrow_w + none_w

    if moat_total > 0:
        moat_dist = {
            "wide_pct": round(wide_w / moat_total, 6),
            "narrow_pct": round(narrow_w / moat_total, 6),
            "none_pct": round(none_w / moat_total, 6),
        }
    else:
        moat_dist = {"wide_pct": None, "narrow_pct": None, "none_pct": None}

    # Weighted average P/FV
    pfv_holders = [(h["weight"], h["price_to_fv"]) for h in covered if h.get("price_to_fv") is not None]
    if pfv_holders:
        pfv_weight_sum = sum(w for w, _ in pfv_holders)
        weighted_pfv = sum(w * v for w, v in pfv_holders) / pfv_weight_sum if pfv_weight_sum > 0 else None
        weighted_pfv = round(weighted_pfv, 6) if weighted_pfv is not None else None
    else:
        weighted_pfv = None

    # Weighted average star rating
    star_holders = [(h["weight"], h["star_rating"]) for h in covered if h.get("star_rating") is not None]
    if star_holders:
        star_weight_sum = sum(w for w, _ in star_holders)
        weighted_stars = sum(w * s for w, s in star_holders) / star_weight_sum if star_weight_sum > 0 else None
        weighted_stars = round(weighted_stars, 4) if weighted_stars is not None else None
    else:
        weighted_stars = None

    # Weighted average ESG risk score
    esg_holders = [(h["weight"], h["esg_risk_score"]) for h in holdings if h.get("esg_risk_score") is not None]
    if esg_holders:
        esg_weight_sum = sum(w for w, _ in esg_holders)
        weighted_esg = sum(w * s for w, s in esg_holders) / esg_weight_sum if esg_weight_sum > 0 else None
        weighted_esg = round(weighted_esg, 4) if weighted_esg is not None else None
    else:
        weighted_esg = None

    # Portfolio quality score
    # Compute per-holding scores, then take weighted average over covered holdings
    qs_holders = []
    for h in covered:
        ms = moat_to_score(h.get("moat_rating"))
        ps = pfv_to_score(h.get("price_to_fv"))
        sr = h.get("star_rating")
        qs = compute_holding_quality_score(ms, ps, sr)
        if qs is not None:
            qs_holders.append((h["weight"], qs))

    if qs_holders:
        qs_weight_sum = sum(w for w, _ in qs_holders)
        portfolio_qs = sum(w * q for w, q in qs_holders) / qs_weight_sum if qs_weight_sum > 0 else None
        portfolio_qs = round(portfolio_qs, 2) if portfolio_qs is not None else None
    else:
        portfolio_qs = None

    low_coverage_warning = coverage_pct < 0.5

    return {
        "aggregate_moat_distribution": moat_dist,
        "weighted_avg_pfv": weighted_pfv,
        "weighted_avg_star_rating": weighted_stars,
        "weighted_avg_esg_risk_score": weighted_esg,
        "quality_score": portfolio_qs,
        "low_coverage_warning": low_coverage_warning,
        "coverage_pct": round(coverage_pct, 6),
        "covered_weight": round(covered_weight, 6),
        "uncovered_tickers": [h["ticker"] for h in uncovered],
        "total_tickers": len(holdings),
        "covered_tickers": len(covered),
    }


def enrich_holding(h: dict) -> dict:
    """Add component scores to a holding dict."""
    h = dict(h)
    ms = moat_to_score(h.get("moat_rating"))
    ps = pfv_to_score(h.get("price_to_fv"))
    sr = h.get("star_rating")

    h["moat_component"] = round(ms * 40, 2) if ms is not None else None
    h["valuation_component"] = round(ps * 30, 2) if ps is not None else None
    h["star_component"] = round((sr / 5.0) * 30, 2) if sr is not None else None
    h["holding_quality_score"] = compute_holding_quality_score(ms, ps, sr)
    return h


# ---------------------------------------------------------------------------
# Placeholder mode
# ---------------------------------------------------------------------------

PLACEHOLDER_OUTPUT = {
    "_note": (
        "No --data argument provided. This script requires pre-fetched Morningstar quality data. "
        "The agent should: (1) use the Morningstar MCP ID lookup tool to resolve tickers to Morningstar IDs, "
        "(2) fetch moat_rating, star_rating, price_to_fv, esg_risk_score, and esg_risk_category "
        "for each holding using the Morningstar MCP data tool "
        "(see _providers-internal/morningstar/portfolio-holdings-quality.md for field IDs), "
        "(3) pass the collected data as a JSON array to this script via --data."
    ),
    "holdings_quality": [],
    "aggregate_moat_distribution": {"wide_pct": None, "narrow_pct": None, "none_pct": None},
    "weighted_avg_pfv": None,
    "weighted_avg_star_rating": None,
    "weighted_avg_esg_risk_score": None,
    "quality_score": None,
    "low_coverage_warning": True,
    "coverage_pct": 0.0,
    "covered_weight": 0.0,
    "uncovered_tickers": [],
    "total_tickers": 0,
    "covered_tickers": 0,
}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Aggregate portfolio holdings quality metrics from pre-fetched Morningstar data."
    )
    parser.add_argument(
        "--data",
        default=None,
        help="JSON array of per-holding quality data. See data-contract.md for schema.",
    )
    args = parser.parse_args()

    if not args.data:
        print(json.dumps(PLACEHOLDER_OUTPUT, indent=2))
        return

    # Parse input data
    try:
        holdings_raw = json.loads(args.data)
    except json.JSONDecodeError as e:
        print(json.dumps({"error": f"Invalid JSON in --data: {e}"}), file=sys.stderr)
        sys.exit(1)

    if not isinstance(holdings_raw, list) or len(holdings_raw) == 0:
        print(json.dumps({"error": "--data must be a non-empty JSON array."}), file=sys.stderr)
        sys.exit(1)

    # Validate required fields
    for i, h in enumerate(holdings_raw):
        if "ticker" not in h or "weight" not in h:
            print(json.dumps({"error": f"Entry {i} missing 'ticker' or 'weight'."}), file=sys.stderr)
            sys.exit(1)

    # Normalise weights
    total_weight = sum(h.get("weight", 0.0) for h in holdings_raw)
    if total_weight <= 0:
        print(json.dumps({"error": "Sum of weights must be positive."}), file=sys.stderr)
        sys.exit(1)
    for h in holdings_raw:
        h["weight"] = h["weight"] / total_weight

    # Enrich holdings with component scores
    holdings_enriched = [enrich_holding(h) for h in holdings_raw]

    # Compute aggregates
    aggregates = compute_aggregates(holdings_enriched)

    output = {
        "holdings_quality": holdings_enriched,
        **aggregates,
    }

    print(json.dumps(output, default=str))


if __name__ == "__main__":
    main()
