from __future__ import annotations

from dataclasses import asdict
from typing import Dict, List

from .models import (
    Company,
    CompanyEvaluation,
    Decision,
    DriftResult,
    InvariantResult,
    InvariantStatus,
    Witness,
)


CRITICAL_INVARIANTS = {
    "Bedeutungsinvariante",
    "Witness-Invariante",
    "Closure-Invariante",
    "Scaling-H1",
    "Scaling-H2",
}


class JackpotEngine:
    def evaluate(self, company: Company, witnesses: List[Witness], invariants: List[InvariantResult], drift: DriftResult) -> CompanyEvaluation:
        evaluation = CompanyEvaluation(company=company, witnesses=witnesses, invariants=invariants, drift=drift)
        evaluation.decision, evaluation.decision_reason = self._decide(evaluation)
        return evaluation

    def _decide(self, evaluation: CompanyEvaluation):
        if evaluation.company.primary_state == "UNKNOWN":
            return Decision.UNKNOWN, "Ontologie unklar"

        if not evaluation.witnesses:
            return Decision.ESCALATE_FOR_MORE_EVIDENCE, "Keine Witnesses"

        if any(w.strength < 0.4 for w in evaluation.witnesses):
            return Decision.ESCALATE_FOR_MORE_EVIDENCE, "Witness-Stärke zu schwach"

        inv_map: Dict[str, InvariantResult] = {i.name: i for i in evaluation.invariants}
        for name in CRITICAL_INVARIANTS:
            inv = inv_map.get(name)
            if inv is None or inv.status == InvariantStatus.UNKNOWN:
                return Decision.ESCALATE_FOR_MORE_EVIDENCE, f"Kritische Invariante unklar: {name}"
            if inv.status == InvariantStatus.BROKEN:
                return Decision.REJECT, f"Kritische Invariante gebrochen: {name}"

        if evaluation.drift.drift_score >= 70:
            return Decision.REJECT, "Drift zu hoch"
        if evaluation.drift.drift_score >= 45:
            return Decision.TIER_B_WATCH, "Drift erhöht, beobachten"

        fragile_count = sum(1 for i in evaluation.invariants if i.status == InvariantStatus.FRAGILE)
        if fragile_count >= 3:
            return Decision.TIER_B_WATCH, "Zu viele fragile Invarianten"

        return Decision.TIER_A_PASS, "Strukturell stabil und driftarm"


def evaluation_to_dict(evaluation: CompanyEvaluation):
    data = asdict(evaluation)
    data["decision"] = evaluation.decision.value if evaluation.decision else None
    return data
