from snappos_engine.reporting import build_daily_markdown_report


def test_build_daily_markdown_report_contains_sections():
    evaluations = [
        {
            "company": {"ticker": "OKLO", "primary_state": "OPTIONALITY_CLUSTER"},
            "decision": "TIER_B_WATCH",
            "decision_reason": "watch",
            "drift": {"drift_score": 40},
        },
        {
            "company": {"ticker": "XYZ", "primary_state": "STORY_STOCK"},
            "decision": "ESCALATE_FOR_MORE_EVIDENCE",
            "decision_reason": "missing witness",
            "drift": {"drift_score": 75},
        },
    ]
    md = build_daily_markdown_report(evaluations)
    assert "# SnapOS Daily Control Report" in md
    assert "## Decision Distribution" in md
    assert "## Top Survivors (Pass/Watch)" in md
    assert "OKLO" in md
