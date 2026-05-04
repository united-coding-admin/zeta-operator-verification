from snappos_engine.pipeline import TypedEventNormalizer


def test_normalizer_applies_source_hierarchy():
    n = TypedEventNormalizer()
    ev = n.normalize({"event_type": "10-K", "raw_fact": "annual", "source_type": "SEC_FILING"})
    assert ev.event_type == "annual_results"
    assert ev.source_rank == 1


def test_normalizer_unknown_event_high_ambiguity():
    n = TypedEventNormalizer()
    ev = n.normalize({"event_type": "weird_custom_type", "raw_fact": "x", "source_type": "NEWS"})
    assert ev.event_type == "unknown_event"
    assert ev.ambiguity_level >= 0.8


def test_normalizer_clamps_rank_for_weak_sources():
    n = TypedEventNormalizer()
    ev = n.normalize({"event_type": "partnership", "raw_fact": "rumor", "source_type": "UNVERIFIED", "source_rank": 1})
    assert ev.source_rank == 4
    assert ev.ambiguity_level >= 0.55


def test_normalizer_maps_extended_event_taxonomy():
    n = TypedEventNormalizer()
    ev = n.normalize({"event_type": "order_backlog", "raw_fact": "book-to-bill improved", "source_type": "TRUSTED_DATA_VENDOR"})
    assert ev.event_type == "demand_signal"
