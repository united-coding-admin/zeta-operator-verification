from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class Decision(str, Enum):
    TIER_A_PASS = "TIER_A_PASS"
    TIER_B_WATCH = "TIER_B_WATCH"
    REJECT = "REJECT"
    ESCALATE_FOR_MORE_EVIDENCE = "ESCALATE_FOR_MORE_EVIDENCE"
    UNKNOWN = "UNKNOWN"


class InvariantStatus(str, Enum):
    STABLE = "stable"
    FRAGILE = "fragile"
    BROKEN = "broken"
    UNKNOWN = "unknown"


@dataclass
class Company:
    ticker: str
    name: str
    market_cap: float
    avg_dollar_volume: float
    primary_state: str
    secondary_state: str = "UNKNOWN"
    identity: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Witness:
    claim_supported: str
    source: str
    strength: float
    alternative_rejected: str


@dataclass
class InvariantResult:
    name: str
    status: InvariantStatus
    reason: str


@dataclass
class DriftResult:
    drift_score: float
    drift_types: List[str] = field(default_factory=list)


@dataclass
class TypedEvent:
    event_type: str
    raw_fact: str
    source_rank: int
    ambiguity_level: float


@dataclass
class StateResult:
    primary_state: str
    secondary_state: str
    confidence: float
    rejected_alternatives: List[str] = field(default_factory=list)


@dataclass
class CompanyEvaluation:
    company: Company
    events: List[TypedEvent] = field(default_factory=list)
    witnesses: List[Witness] = field(default_factory=list)
    invariants: List[InvariantResult] = field(default_factory=list)
    drift: Optional[DriftResult] = None
    state_result: Optional[StateResult] = None
    decision: Optional[Decision] = None
    decision_reason: str = ""
    escalation: Optional[EscalationRecord] = None


@dataclass
class EscalationRecord:
    ticker: str
    reason: str
    severity: str
    conflict_count: int
