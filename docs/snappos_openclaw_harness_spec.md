# SnapOS Jackpot Engine v1 — OpenClaw Agentennetz + Harness-Schicht

## Zweck
Diese Spezifikation beschreibt eine **fail-close, semantische Scan-Engine** für asymmetrische Aktien-Thesen.
Das System trennt strikt:

- **Strukturelle Auswahl** (State, Witness, Invarianten, Drift)
- **Taktischen Einstieg** (Setup/Entry erst nach strukturellem Überleben)

Zielzustände:

- `TIER_A_PASS`
- `TIER_B_WATCH`
- `REJECT`
- `ESCALATE_FOR_MORE_EVIDENCE`
- `UNKNOWN`

Optionaler Taktikstatus:

- `SETUP_NOT_READY`
- `SETUP_BUILDING`
- `ENTRY_READY`
- `AVOID_UNSTABLE`

---

## Architektur (Target Stack)

```text
SnapOS UI
   │
Harness Orchestrator (Policy, Routing, Audit, Fail-Close)
   │
OpenClaw Agent Network
   ├─ Universe Agent
   ├─ Identity Agent
   ├─ Event Typing Agent
   ├─ State Ontology Agent
   ├─ Invariant Agent
   ├─ Witness Agent
   ├─ Drift/DASR Agent
   ├─ Decision Agent
   └─ Tactical Overlay Agent
   │
Data Connectors (OpenFIGI, SEC EDGAR, Fundamentals/Insider, Market Feed)
```

### Rollen

- **SnapOS**: Control-Room-UI, Versioning, Human-Override mit Begründungspflicht.
- **Harness-Schicht**: deterministische Regeln, Agenten-Orchestrierung, Konfliktmanagement, Audit-Trail, Fail-Close-Gates.
- **OpenClaw Agentennetz**: spezialisierte Agenten, die jeweils klaren Input/Output-Vertrag haben.

---

## Harte Invarianten

1. **Bedeutungsinvariante**: gleiche Evidenz darf nicht zu beliebiger State-Umetikettierung führen.
2. **Moat-Invariante**: Moat-Claims nur mit multi-source Stabilität.
3. **Adoption-Invariante**: mindestens 2 unabhängige Witness-Kanäle.
4. **Cheapness-Invariante**: kein „billig weil gefallen".
5. **Execution-Invariante**: binärer Single-Event-Risk => Fragility/Escalate.
6. **Temporal-Invariante**: stabiler Sachverhalt => stabile Klassifikation über Zeit.
7. **Witness-Invariante**: keine Aussage ohne Zeuge.
8. **Closure-Invariante**: außerhalb Ontologie => `UNKNOWN` oder `ESCALATE`.
9. **Scaling-Invariante (H1–H4)**:
   - H1 Non-linear revenue expansion
   - H2 Cost decoupling
   - H3 Moat-locked scaling
   - H4 Path visibility

---

## Pipeline

```text
Universe → Identity → Data Intake → Typed Events → State
→ Invariants (inkl. H1–H4) → Witness Bundles → DASR/Drift
→ Decision → (optional) Tactical Overlay
```

---

## Modulverträge (I/O)

### 1) Universe Builder
**Input:** Märkte, Mindestliquidität, Mindest-Market-Cap, Ausschlüsse.
**Output:** versioniertes Universum mit Inclusion/Exclusion-Reason.

### 2) Instrument Identity Layer
**Input:** Ticker/ISIN/Exchange-Rohdaten.
**Output:** canonical `security_id`, FIGI/ISIN/Ticker-Mapping, Primary Listing.

### 3) Typed Event Layer
**Input:** Filings, Earnings, Insider, Partnerships, Regulatory, OHLCV-Metadaten.
**Output:** normalisierte Events (`event_type`, `date`, `ambiguity_level`, `source_rank`).

### 4) Ontology + State Engine
**Output:** `primary_state`, `secondary_state`, `confidence`, `rejected_alternatives`.

State-Klassen v1:
- `EARLY_PLATFORM`
- `INFRASTRUCTURE_GATEKEEPER`
- `DEEP_VALUE_STATE_SHIFT`
- `OPTIONALITY_CLUSTER`
- `REGULATORY_MOAT_EXPANSION`
- `DEMAND_INFLECTION`
- `HYPE_WITHOUT_MOAT`
- `DILUTION_TRAP`
- `CYCLICAL_FAKEOUT`
- `STORY_STOCK`
- `MATURE_COMPOUNDER`
- `UNKNOWN`

### 5) Invariant Engine
**Output pro Invariante:** `stable | fragile | broken | unknown` + severity + rationale.

### 6) Witness Engine
**Output:** claim-gebundene Witnesses inkl. Alternative + Rejection Reason.

Witness-Felder:
- `witness_id`
- `claim_supported`
- `evidence`
- `source`
- `source_rank`
- `date`
- `why_it_matters`
- `invariant_tested`
- `alternative_rejected`
- `rejection_reason`
- `strength`

### 7) DASR / Drift Engine
Drift-Typen:
- narrative drift
- witness-conflict drift
- execution fragility drift
- scaling drift
- ontology/class-switch drift
- dependency concentration drift

**Output:** `drift_score`, `drift_type[]`, `conflict_count`, `escalation_flag`.

### 8) Decision Engine
Decision Policy (fail-close):
- kein zentraler Witness => kein Pass
- Witness-Konflikt hoch => `ESCALATE`
- kritische Invariante broken => `REJECT`
- Ontologie unklar => `UNKNOWN`
- TIER_A nur wenn strukturell stabil + H1–H4 nicht gebrochen + Drift unter Schwellwert

### 9) Tactical Overlay (nur Survivor)
Nur wenn Decision in `{TIER_A_PASS, TIER_B_WATCH}`.

Output:
- `SETUP_NOT_READY`
- `SETUP_BUILDING`
- `ENTRY_READY`
- `AVOID_UNSTABLE`

---

## Harness-Schicht: Governance

1. **Deterministisches Routing**: Agenten in fester Reihenfolge, kein Wildwuchs.
2. **Conflict Resolver**: widersprüchliche Agentenoutputs => Escalation Queue.
3. **Policy Guardrails**: harte Fail-Close-Regeln vor jeder Freigabe.
4. **Versioning**: Thesis-, State- und Decision-Version je Titel.
5. **Audit Trail**: jede Freigabe mit Witness-Kette und Entscheidungsbegründung.
6. **Human Override**: nur mit Pflichtbegründung + diff-Log.

---

## UI-Onepager (SnapOS)

### Linke Spalte: Universe Control
- Ticker, Name, Primary State, Decision, Asymmetry, Drift, Witness Count.

### Mitte: Decision Console
- Primary/Secondary State, Confidence, Decision
- Asymmetry / Fragility / Drift / Semantic Stability
- Thesis Summary (2–4 Sätze), Failure Mode
- Scaling-Invariante H1–H4 Status

### Rechte Spalte: Proof Panel
Tabs:
- Witnesses
- Invariants
- Rejected Alternatives
- Drift Alerts
- Thesis Versions

### Unten: Tactical Layer
- Setup State, Entry Readiness, Liquidity, Risk Box, optional Chart

---

## MVP-Umsetzung (3 Phasen)

### Phase 1 — Regelkern (ohne Vollautomation)
- Ontologie finalisieren
- Invarianten inkl. H1–H4 finalisieren
- Witness-Hierarchie fixieren
- Decision-Policy in Harness kodifizieren

### Phase 2 — Manuelles Audit-Set
- 20–50 Titel manuell durch Pipeline
- gezielt auf Invarianzbrüche/Drift testen
- Regeln nachschärfen

### Phase 3 — Teilautomation
- Data Intake + Typed Events
- State/Invariants/Witness/DASR automatisieren
- UI anbinden
- Tactical Overlay zuletzt

---

## Akzeptanzkriterien v1

- `UNKNOWN/ESCALATE/REJECT` sind sichtbare und häufige Normalzustände.
- Jede Entscheidung ist auditierbar (State + Witness + Invariant + Drift).
- Keine stillen Empfehlungen.
- Struktureller Pass und taktische Freigabe sind strikt getrennt.
- System reduziert ein großes Universum auf wenige belastbare Kandidaten.
