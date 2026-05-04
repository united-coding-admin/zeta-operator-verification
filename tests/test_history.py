from snappos_engine.history import classify_delta
from snappos_engine.storage.sqlite_store import SQLiteAuditStore


def test_classify_delta_primary_change():
    assert classify_delta("A", "B", "X", "X") == "PRIMARY_STATE_CHANGE"


def test_store_diff_thesis_versions(tmp_path):
    db = tmp_path / "engine.db"
    store = SQLiteAuditStore(str(db))
    store.save_thesis_version("OKLO", "OPTIONALITY_CLUSTER", "REGULATORY_MOAT_EXPANSION", "initial")
    store.save_thesis_version("OKLO", "INFRASTRUCTURE_GATEKEEPER", "REGULATORY_MOAT_EXPANSION", "reframed")

    delta = store.diff_thesis_versions("OKLO", 1, 2)
    assert delta.delta_classification == "PRIMARY_STATE_CHANGE"
    assert delta.from_primary == "OPTIONALITY_CLUSTER"
    assert delta.to_primary == "INFRASTRUCTURE_GATEKEEPER"
