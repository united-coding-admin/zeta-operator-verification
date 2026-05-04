from snappos_engine.pipeline import HarnessOrchestrator
from snappos_engine.storage.sqlite_store import SQLiteAuditStore


def test_store_persists_evaluation_and_versions(tmp_path):
    db = tmp_path / "engine.db"
    store = SQLiteAuditStore(str(db))
    harness = HarnessOrchestrator()

    payload = {
        "company": {
            "ticker": "OKLO",
            "name": "Oklo",
            "market_cap": 1,
            "avg_dollar_volume": 1,
            "primary_state": "OPTIONALITY_CLUSTER",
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
        "drift": {"drift_score": 10, "drift_types": []},
    }

    evaluation = harness.evaluate_payload(payload)
    eid = store.save_evaluation(evaluation)
    ver = store.save_thesis_version("OKLO", "OPTIONALITY_CLUSTER", "UNKNOWN", "initial")

    assert eid > 0
    assert ver == 1
    recent = store.list_recent("OKLO", limit=1)
    assert recent[0]["decision"] == "TIER_A_PASS"


def test_store_saves_escalation(tmp_path):
    db = tmp_path / "engine.db"
    store = SQLiteAuditStore(str(db))
    esc_id = store.save_escalation("XYZ", "Witness conflict detected", "medium", 1)
    assert esc_id > 0


def test_escalation_queue_list_and_resolve(tmp_path):
    db = tmp_path / "engine.db"
    store = SQLiteAuditStore(str(db))
    esc_id = store.save_escalation("XYZ", "Witness conflict detected", "medium", 1)

    open_items = store.list_open_escalations()
    assert any(item["id"] == esc_id for item in open_items)

    resolved = store.resolve_escalation(esc_id, "reviewer1", "validated")
    assert resolved is True
    open_items_after = store.list_open_escalations()
    assert all(item["id"] != esc_id for item in open_items_after)
