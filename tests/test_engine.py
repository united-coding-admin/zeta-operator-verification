from snappos_engine.pipeline import HarnessOrchestrator


def test_reject_when_critical_invariant_broken():
    harness = HarnessOrchestrator()
    result = harness.evaluate_payload(
        {
            "company": {
                "ticker": "ABC",
                "name": "ABC",
                "market_cap": 2_000_000_000,
                "avg_dollar_volume": 5_000_000,
                "primary_state": "EARLY_PLATFORM",
            },
            "events": [{"event_type": "guidance_update", "raw_fact": "new contract", "source_rank": 1, "ambiguity_level": 0.2}],
            "witnesses": [{"claim_supported": "claim", "source": "filing", "strength": 0.9, "alternative_rejected": "alt"}],
            "invariants": [
                {"name": "Bedeutungsinvariante", "status": "stable", "reason": ""},
                {"name": "Witness-Invariante", "status": "stable", "reason": ""},
                {"name": "Closure-Invariante", "status": "stable", "reason": ""},
                {"name": "Scaling-H1", "status": "broken", "reason": ""},
                {"name": "Scaling-H2", "status": "stable", "reason": ""},
                {"name": "Scaling-H3", "status": "stable", "reason": ""},
                {"name": "Scaling-H4", "status": "stable", "reason": ""},
            ],
            "drift": {"drift_score": 20, "drift_types": []},
        }
    )
    assert result.decision.value == "REJECT"


def test_watch_when_high_drift():
    harness = HarnessOrchestrator()
    result = harness.evaluate_payload(
        {
            "company": {
                "ticker": "ABC",
                "name": "ABC",
                "market_cap": 2_000_000_000,
                "avg_dollar_volume": 5_000_000,
                "primary_state": "EARLY_PLATFORM",
            },
            "events": [],
            "witnesses": [{"claim_supported": "claim", "source": "filing", "strength": 0.9, "alternative_rejected": "alt"}],
            "invariants": [
                {"name": "Bedeutungsinvariante", "status": "stable", "reason": ""},
                {"name": "Witness-Invariante", "status": "stable", "reason": ""},
                {"name": "Closure-Invariante", "status": "stable", "reason": ""},
                {"name": "Scaling-H1", "status": "stable", "reason": ""},
                {"name": "Scaling-H2", "status": "stable", "reason": ""},
                {"name": "Scaling-H3", "status": "stable", "reason": ""},
                {"name": "Scaling-H4", "status": "stable", "reason": ""},
            ],
            "drift": {"drift_score": 50, "drift_types": []},
        }
    )
    assert result.decision.value == "TIER_B_WATCH"


def test_escalate_on_witness_conflict():
    harness = HarnessOrchestrator()
    result = harness.evaluate_payload(
        {
            "company": {
                "ticker": "XYZ",
                "name": "XYZ",
                "market_cap": 2_000_000_000,
                "avg_dollar_volume": 5_000_000,
                "primary_state": "EARLY_PLATFORM",
            },
            "events": [],
            "witnesses": [
                {"claim_supported": "moat", "source": "filing", "strength": 0.9, "alternative_rejected": "none"},
                {"claim_supported": "moat", "source": "call", "strength": 0.8, "alternative_rejected": "weak_moat"},
            ],
            "invariants": [
                {"name": "Bedeutungsinvariante", "status": "stable", "reason": ""},
                {"name": "Witness-Invariante", "status": "stable", "reason": ""},
                {"name": "Closure-Invariante", "status": "stable", "reason": ""},
                {"name": "Scaling-H1", "status": "stable", "reason": ""},
                {"name": "Scaling-H2", "status": "stable", "reason": ""},
                {"name": "Scaling-H3", "status": "stable", "reason": ""},
                {"name": "Scaling-H4", "status": "stable", "reason": ""},
            ],
            "drift": {"drift_score": 10, "drift_types": []},
        }
    )
    assert result.decision.value == "ESCALATE_FOR_MORE_EVIDENCE"
    assert result.escalation is not None


def test_escalate_on_insufficient_event_normalization():
    harness = HarnessOrchestrator()
    result = harness.evaluate_payload(
        {
            "company": {
                "ticker": "BAD",
                "name": "BadCo",
                "market_cap": 1_000_000_000,
                "avg_dollar_volume": 1_000_000,
                "primary_state": "EARLY_PLATFORM",
            },
            "events": [
                {"event_type": "", "raw_fact": "unknown", "source_type": "NEWS"},
                {"event_type": "", "raw_fact": "unknown2", "source_type": "NEWS"},
                {"event_type": "10-K", "raw_fact": "annual", "source_type": "SEC_FILING"},
            ],
            "witnesses": [{"claim_supported": "claim", "source": "filing", "strength": 0.9, "alternative_rejected": "alt"}],
            "invariants": [
                {"name": "Bedeutungsinvariante", "status": "stable", "reason": ""},
                {"name": "Witness-Invariante", "status": "stable", "reason": ""},
                {"name": "Closure-Invariante", "status": "stable", "reason": ""},
                {"name": "Scaling-H1", "status": "stable", "reason": ""},
                {"name": "Scaling-H2", "status": "stable", "reason": ""},
                {"name": "Scaling-H3", "status": "stable", "reason": ""},
                {"name": "Scaling-H4", "status": "stable", "reason": ""},
            ],
        }
    )
    assert result.decision.value == "ESCALATE_FOR_MORE_EVIDENCE"
    assert result.decision_reason.startswith("Event normalization insufficient")
