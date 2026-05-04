# SnapOS Runbook: API-Anbindung, Hardening, UX-Tests

## 1) Entscheidung jetzt: API-Anbindung **vor** Hardening (empfohlen)

Reihenfolge:
1. API-Anbindung Ende-zu-Ende stabil lauffähig machen
2. Danach Hardening (Resilienz/Observability/Export)
3. Parallel UX-Tests auf den Control-Room

Grund:
- Ohne echte Datenpfade optimiert man nur Annahmen.
- Hardening wirkt erst sinnvoll auf reale Last-/Fehlermuster.

---

## 2) API-Anbindung: konkret lauffähig machen

## 2.1 Zielzustand

Pipeline:
`Universe -> Identity(OpenFIGI) -> Filings(SEC EDGAR) -> Event Normalizer -> State/Invariant/Witness/Drift -> Decision -> Control Room`

## 2.2 Minimaler Produktionspfad (v1)

- **Identity**: OpenFIGI (`--use-openfigi`)
- **Filings**: SEC EDGAR (`--use-edgar --cik-map`)
- **Persistenz**: SQLite (`--persist --db ...`)
- **UI-Daten**: Export `--export-control-room`

Beispiel:

```bash
PYTHONPATH=src python -m snappos_engine.cli \
  --input data/sample_companies.json \
  --use-openfigi --openfigi-api-key "$OPENFIGI_API_KEY" \
  --use-edgar --edgar-user-agent "SnapOSEngine/1.0 your@email" --cik-map data/cik_map.json \
  --persist --db data/snappos_engine.db \
  --export-control-room frontend/control_room.json
```

## 2.3 API-Checkliste

- OpenFIGI Key vorhanden
- SEC User-Agent gesetzt
- Ticker->CIK Mapping vorhanden/aktuell
- Connector-Fehler führen zu `ESCALATE/UNKNOWN` (kein stilles Pass)

---

## 3) Hardening: direkt danach

## 3.1 Resilienz
- Circuit-Breaker pro Connector
- Exponential Backoff + Jitter
- Timeout-Budgets pro Modul
- Dead-letter Queue für fehlerhafte Payloads

## 3.2 Observability
- Strukturierte Logs (ticker, module, decision, reason)
- Metriken:
  - decision distribution (Pass/Watch/Reject/Escalate/Unknown)
  - escalation rate
  - unknown_event_ratio
  - drift_type frequency
- Daily health report

## 3.3 Export
- Deterministische Markdown/PDF-Thesis-Exports
- Snapshot mit Witness-Kette + Invarianten + Drift

---

## 4) UX-Tests vor Enttäuschung

## 4.1 Task-basierte Smoke-Tests (Muss)

1. Nutzer findet in <10s:
   - Was ist der State?
   - Welche Decision?
   - Warum?
2. Nutzer erkennt in <10s:
   - Escalate/Unknown sind valide Endzustände
3. Nutzer kann die Begründung auditieren:
   - Witnesses
   - Invariants
   - Drift Alerts

## 4.2 Fail-Close UX-Tests

- Fall A: Missing Witness => darf **nicht** Pass werden
- Fall B: Witness-Konflikt => sichtbare Eskalation
- Fall C: hoher unknown_event_ratio => Escalation sichtbar
- Fall D: Drift hoch => Watch/Reject statt Pass

## 4.3 Regression UX-Tests

- Decision-Farbkodierung konsistent
- Filter/Search in Universe stabil
- Control-Room JSON ohne Rendering-Absturz

---

## 5) Definition of Done (DoD) v1

- API-Pipeline läuft E2E mit echten OpenFIGI/EDGAR Daten
- Kein stiller Pass bei Datenfehlern
- Escalation Queue aktiv und reviewbar
- Control Room beantwortet 3 Kernfragen in 10 Sekunden:
  - Was ist es?
  - Darf es durch?
  - Warum?
- Täglicher Run produziert reproduzierbare Audits
