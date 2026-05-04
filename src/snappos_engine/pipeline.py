from __future__ import annotations

from dataclasses import asdict
from typing import Dict, Iterable, List

from .models import (
    Company,
    CompanyEvaluation,
    Decision,
    DriftResult,
    EscalationRecord,
    InvariantResult,
    InvariantStatus,
    StateResult,
    TypedEvent,
    Witness,
)


class TypedEventNormalizer:
    SOURCE_RANK = {
        "SEC_FILING": 1,
        "COMPANY_IR": 1,
        "TRUSTED_DATA_VENDOR": 2,
        "NEWS": 3,
        "UNVERIFIED": 4,
    }

    EVENT_MAP = {
        "10-K": "annual_results",
        "10-Q": "quarterly_results",
        "8-K": "material_event",
        "guidance_update": "guidance_event",
        "guidance_cut": "guidance_event",
        "insider_buy": "insider_signal",
        "insider_sell": "insider_signal",
        "equity_raise": "financing_risk",
        "dilution": "financing_risk",
        "424B5": "financing_risk",
        "S-3": "financing_risk",
        "partnership": "commercial_signal",
        "product_launch": "commercial_signal",
        "order_backlog": "demand_signal",
        "regulatory_approval": "regulatory_event",
    }

    def normalize(self, raw: dict) -> TypedEvent:
        raw_type = raw.get("event_type", "")
        normalized_type = self.EVENT_MAP.get(raw_type, raw_type)
        if not normalized_type:
            normalized_type = "unknown_event"
        if normalized_type not in self.EVENT_MAP.values() and raw_type not in self.EVENT_MAP:
            normalized_type = "unknown_event"

        source_type = raw.get("source_type", "NEWS")
        default_rank = self.SOURCE_RANK.get(source_type, 4)
        requested_rank = raw.get("source_rank", default_rank)
        # fail-safe: weak source cannot be promoted to stronger rank manually
        source_rank = max(default_rank, requested_rank)
        ambiguity = raw.get("ambiguity_level", 0.8 if normalized_type == "unknown_event" else 0.3)
        if source_rank >= 4 and normalized_type != "unknown_event":
            ambiguity = max(ambiguity, 0.55)

        return TypedEvent(
            event_type=normalized_type,
            raw_fact=raw.get("raw_fact", ""),
            source_rank=source_rank,
            ambiguity_level=ambiguity,
        )


class EventTypingModule:
    def __init__(self) -> None:
        self.normalizer = TypedEventNormalizer()

    def run(self, raw_events: Iterable[dict]) -> List[TypedEvent]:
        return [self.normalizer.normalize(row) for row in raw_events]


class StateModule:
    def run(self, company: Company, events: List[TypedEvent]) -> StateResult:
        if company.primary_state == "UNKNOWN":
            return StateResult("UNKNOWN", "UNKNOWN", 0.2, ["Unklassifiziert"])
        confidence = 0.75 if events else 0.45
        return StateResult(company.primary_state, company.secondary_state, confidence, [])


class InvariantModule:
    BASE_INVARIANTS = (
        "Bedeutungsinvariante",
        "Witness-Invariante",
        "Closure-Invariante",
        "Scaling-H1",
        "Scaling-H2",
        "Scaling-H3",
        "Scaling-H4",
    )

    def run(self, provided: List[InvariantResult]) -> List[InvariantResult]:
        by_name = {i.name: i for i in provided}
        out: List[InvariantResult] = []
        for name in self.BASE_INVARIANTS:
            out.append(by_name.get(name, InvariantResult(name, InvariantStatus.UNKNOWN, "Nicht geliefert")))
        return out


class WitnessModule:
    def run(self, witnesses: List[Witness]) -> List[Witness]:
        return witnesses


class DriftModule:
    def run(self, drift: DriftResult | None, events: List[TypedEvent]) -> DriftResult:
        if drift is not None:
            return drift

        if not events:
            return DriftResult(drift_score=35.0, drift_types=["narrative drift"])

        ambiguity = sum(e.ambiguity_level for e in events) / len(events)

        narrative_score = 20 + ambiguity * 40
        execution_score = 15 + (12 if any(e.event_type == "financing_risk" for e in events) else 0)
        execution_score += 10 if any(e.event_type == "material_event" for e in events) else 0

        scaling_score = 10
        if any(e.event_type in {"demand_signal", "commercial_signal"} for e in events):
            scaling_score -= 3
        if any(e.event_type == "unknown_event" for e in events):
            scaling_score += 15

        blended = min(100.0, max(narrative_score, execution_score, scaling_score))
        drift_types: list[str] = []
        if narrative_score >= 45:
            drift_types.append("narrative drift")
        if execution_score >= 25:
            drift_types.append("execution drift")
        if scaling_score >= 20:
            drift_types.append("scaling drift")

        return DriftResult(drift_score=blended, drift_types=drift_types)


class ConflictModule:
    def run(self, evaluation: CompanyEvaluation) -> EscalationRecord | None:
        unknown_events = sum(1 for e in evaluation.events if e.event_type == "unknown_event")
        if evaluation.events and (unknown_events / len(evaluation.events)) > 0.5:
            return EscalationRecord(
                ticker=evaluation.company.ticker,
                reason="Event normalization insufficient",
                severity="high",
                conflict_count=unknown_events,
            )

        claims: dict[str, set[str]] = {}
        for w in evaluation.witnesses:
            claims.setdefault(w.claim_supported, set()).add(w.alternative_rejected)

        conflict_count = sum(1 for _, alternatives in claims.items() if len(alternatives) > 1)
        if conflict_count == 0:
            return None

        severity = "high" if conflict_count >= 2 else "medium"
        return EscalationRecord(
            ticker=evaluation.company.ticker,
            reason="Witness conflict detected",
            severity=severity,
            conflict_count=conflict_count,
        )


class DecisionModule:
    CRITICAL = {"Bedeutungsinvariante", "Witness-Invariante", "Closure-Invariante", "Scaling-H1", "Scaling-H2"}

    def run(self, evaluation: CompanyEvaluation) -> tuple[Decision, str]:
        if not evaluation.state_result or evaluation.state_result.primary_state == "UNKNOWN":
            return Decision.UNKNOWN, "Ontologie unklar"

        if not evaluation.witnesses:
            return Decision.ESCALATE_FOR_MORE_EVIDENCE, "Keine Witnesses"

        if any(w.strength < 0.4 for w in evaluation.witnesses):
            return Decision.ESCALATE_FOR_MORE_EVIDENCE, "Witness-Stärke zu schwach"

        inv_map: Dict[str, InvariantResult] = {i.name: i for i in evaluation.invariants}
        for name in self.CRITICAL:
            inv = inv_map.get(name)
            if inv is None or inv.status == InvariantStatus.UNKNOWN:
                return Decision.ESCALATE_FOR_MORE_EVIDENCE, f"Kritische Invariante unklar: {name}"
            if inv.status == InvariantStatus.BROKEN:
                return Decision.REJECT, f"Kritische Invariante gebrochen: {name}"

        drift_score = evaluation.drift.drift_score if evaluation.drift else 100
        if drift_score >= 70:
            return Decision.REJECT, "Drift zu hoch"
        if drift_score >= 45:
            return Decision.TIER_B_WATCH, "Drift erhöht"

        if any(i.status == InvariantStatus.FRAGILE for i in evaluation.invariants if i.name in {"Scaling-H3", "Scaling-H4"}):
            return Decision.TIER_B_WATCH, "Scaling-Pfad noch fragil"

        return Decision.TIER_A_PASS, "Strukturell stabil"


class HarnessOrchestrator:
    def __init__(self) -> None:
        self.event_module = EventTypingModule()
        self.state_module = StateModule()
        self.invariant_module = InvariantModule()
        self.witness_module = WitnessModule()
        self.drift_module = DriftModule()
        self.conflict_module = ConflictModule()
        self.decision_module = DecisionModule()

    def evaluate_payload(self, payload: dict) -> CompanyEvaluation:
        company = Company(**payload["company"])
        events = self.event_module.run(payload.get("events", []))
        witnesses = self.witness_module.run([Witness(**w) for w in payload.get("witnesses", [])])
        provided_invariants = [
            InvariantResult(name=i["name"], status=InvariantStatus(i["status"]), reason=i["reason"])
            for i in payload.get("invariants", [])
        ]
        invariants = self.invariant_module.run(provided_invariants)
        drift = self.drift_module.run(
            DriftResult(**payload["drift"]) if payload.get("drift") else None,
            events,
        )
        state_result = self.state_module.run(company, events)

        evaluation = CompanyEvaluation(
            company=company,
            events=events,
            witnesses=witnesses,
            invariants=invariants,
            drift=drift,
            state_result=state_result,
        )
        evaluation.escalation = self.conflict_module.run(evaluation)
        if evaluation.escalation is not None:
            evaluation.decision = Decision.ESCALATE_FOR_MORE_EVIDENCE
            evaluation.decision_reason = f"{evaluation.escalation.reason} ({evaluation.escalation.conflict_count})"
        else:
            evaluation.decision, evaluation.decision_reason = self.decision_module.run(evaluation)
        return evaluation


def evaluation_to_dict(evaluation: CompanyEvaluation) -> dict:
    data = asdict(evaluation)
    data["decision"] = evaluation.decision.value if evaluation.decision else None
    return data
