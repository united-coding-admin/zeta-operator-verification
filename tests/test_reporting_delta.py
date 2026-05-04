from snappos_engine.reporting import build_delta_markdown_report


def test_build_delta_report_detects_changes():
    previous = [
        {"company": {"ticker": "OKLO", "primary_state": "OPTIONALITY_CLUSTER"}, "decision": "TIER_B_WATCH"}
    ]
    current = [
        {
            "company": {"ticker": "OKLO", "primary_state": "INFRASTRUCTURE_GATEKEEPER"},
            "decision": "ESCALATE_FOR_MORE_EVIDENCE",
            "decision_reason": "conflict",
        }
    ]
    md = build_delta_markdown_report(current, previous)
    assert "state OPTIONALITY_CLUSTER -> INFRASTRUCTURE_GATEKEEPER" in md
    assert "New Escalations" in md
