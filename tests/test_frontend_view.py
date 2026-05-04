from snappos_engine.frontend_view import build_control_room_view


def test_build_control_room_view_structure():
    evaluations = [
        {
            "company": {
                "ticker": "OKLO",
                "name": "Oklo",
                "primary_state": "OPTIONALITY_CLUSTER",
                "secondary_state": "REGULATORY_MOAT_EXPANSION",
            },
            "decision": "TIER_B_WATCH",
            "decision_reason": "Scaling-Pfad noch fragil",
            "drift": {"drift_score": 40, "drift_types": ["narrative drift"]},
            "witnesses": [{"claim_supported": "x", "alternative_rejected": "story only"}],
            "invariants": [{"name": "Bedeutungsinvariante", "status": "fragile"}],
        }
    ]
    view = build_control_room_view(evaluations)
    assert "universe_control" in view
    assert view["decision_console"]["ticker"] == "OKLO"
    assert view["decision_console"]["fragility_score"] == 1
    assert view["proof_panel"]["drift_alerts"] == ["narrative drift"]
