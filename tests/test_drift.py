from snappos_engine.pipeline import DriftModule
from snappos_engine.models import TypedEvent


def test_drift_module_separates_execution_and_narrative():
    module = DriftModule()
    events = [
        TypedEvent(event_type="financing_risk", raw_fact="raise", source_rank=1, ambiguity_level=0.2),
        TypedEvent(event_type="material_event", raw_fact="delay", source_rank=1, ambiguity_level=0.3),
    ]
    drift = module.run(None, events)
    assert "execution drift" in drift.drift_types


def test_drift_module_flags_scaling_drift_for_unknowns():
    module = DriftModule()
    events = [
        TypedEvent(event_type="unknown_event", raw_fact="x", source_rank=4, ambiguity_level=0.9),
        TypedEvent(event_type="unknown_event", raw_fact="y", source_rank=4, ambiguity_level=0.9),
    ]
    drift = module.run(None, events)
    assert "scaling drift" in drift.drift_types
    assert "narrative drift" in drift.drift_types
