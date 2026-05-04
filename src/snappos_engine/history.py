from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ThesisDelta:
    ticker: str
    from_version: int
    to_version: int
    from_primary: str
    to_primary: str
    from_secondary: str
    to_secondary: str
    reason_from: str
    reason_to: str
    delta_classification: str


def classify_delta(from_primary: str, to_primary: str, from_secondary: str, to_secondary: str) -> str:
    if from_primary == to_primary and from_secondary == to_secondary:
        return "NO_CHANGE"
    if from_primary != to_primary:
        return "PRIMARY_STATE_CHANGE"
    return "SECONDARY_STATE_CHANGE"
