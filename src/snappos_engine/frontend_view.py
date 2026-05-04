from __future__ import annotations

from typing import Any


def build_control_room_view(evaluations: list[dict[str, Any]]) -> dict[str, Any]:
    universe = []
    for e in evaluations:
        company = e.get("company", {})
        universe.append(
            {
                "ticker": company.get("ticker"),
                "name": company.get("name"),
                "primary_state": company.get("primary_state"),
                "secondary_state": company.get("secondary_state"),
                "decision": e.get("decision"),
                "drift_score": (e.get("drift") or {}).get("drift_score"),
                "witness_count": len(e.get("witnesses") or []),
            }
        )

    first = evaluations[0] if evaluations else {}
    inv = first.get("invariants", [])
    fragile_count = sum(1 for i in inv if i.get("status") == "fragile")
    broken_count = sum(1 for i in inv if i.get("status") == "broken")

    decision_console = {
        "ticker": (first.get("company") or {}).get("ticker"),
        "name": (first.get("company") or {}).get("name"),
        "primary_state": (first.get("company") or {}).get("primary_state"),
        "secondary_state": (first.get("company") or {}).get("secondary_state"),
        "decision": first.get("decision"),
        "drift_score": (first.get("drift") or {}).get("drift_score"),
        "fragility_score": fragile_count,
        "failure_mode": first.get("decision_reason"),
        "semantic_stability": "BROKEN" if broken_count else ("FRAGILE" if fragile_count else "STABLE"),
    }

    proof_panel = {
        "witnesses": first.get("witnesses", []),
        "invariants": inv,
        "rejected_alternatives": [w.get("alternative_rejected") for w in first.get("witnesses", []) if w.get("alternative_rejected")],
        "drift_alerts": (first.get("drift") or {}).get("drift_types", []),
        "thesis_versions": first.get("thesis_versions", []),
    }

    tactical_layer = {
        "setup_state": "SETUP_NOT_READY",
        "entry_readiness": "NOT_READY",
        "liquidity": "UNKNOWN",
        "risk": "MEDIUM",
    }

    return {
        "universe_control": universe,
        "decision_console": decision_console,
        "proof_panel": proof_panel,
        "tactical_layer": tactical_layer,
    }
