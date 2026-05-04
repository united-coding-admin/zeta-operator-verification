# zeta-operator-verification

## SnapOS Jackpot Engine – Umsetzung nach Spezifikation

Aktueller Stand:
- Modulare Harness-Pipeline (Events → State → Invariants → Witnesses → Drift → Decision)
- Fail-Close Decision Policy
- CLI für Batch-Auswertung
- SQLite Audit Trail + Thesis Versioning (neu)

## Wie geht es weiter nach Spezifikation?

### 1) Bereits umgesetzt
- `HarnessOrchestrator` mit Modulfluss
- Kritische Invariantenprüfung
- Drift-basierte Gates
- Persistenz von Entscheidungen und Thesis-Versionen

### 2) Nächste direkte Ausbaustufe (v1.1)
1. **Connector-Layer**
   - OpenFIGI Mapping Adapter
   - SEC EDGAR Filing Adapter
   - Fundamentals/Insider Adapter
2. **Typed Event Normalizer**
   - Rohquellen -> kanonische Eventtypen
3. **State History API**
   - Differenzen zwischen Thesis-Versionen
4. **Escalation Queue**
   - automatische Konfliktfälle für Human Review
5. **Frontend Control Room**
   - Universe / Decision / Proof / Tactical Panels

### 3) Lokaler Run
```bash
pytest -q
PYTHONPATH=src python -m snappos_engine.cli --input data/sample_companies.json
PYTHONPATH=src python -m snappos_engine.cli --input data/sample_companies.json --persist --db data/snappos_engine.db
```

## Vorherige Repository-Info
**A formal operator-theoretic framework for verifying the Riemann Hypothesis via spectral analysis.**


Weitere Roadmap: `docs/implementation_progress.md`


### Frontend MVP

```bash
PYTHONPATH=src python -m snappos_engine.cli --input data/sample_companies.json --export-control-room frontend/control_room.json
python -m http.server 8080 --directory frontend
```
Then open `http://localhost:8080`.


Runbook: `docs/api_hardening_ux_runbook.md`


API Setup Guide: `docs/api_access_setup.md`


Production Checklist: `docs/production_readiness_checklist.md`


### Daily Motivation Report

```bash
PYTHONPATH=src python -m snappos_engine.cli --input data/sample_companies.json --export-daily-report reports/daily_report.md
```


### Delta Report (State/Decision Changes)

```bash
PYTHONPATH=src python -m snappos_engine.cli --input data/sample_companies.json --export-delta-report reports/delta_report.md --previous-evaluations data/sample_companies.json
```


GitHub Sync Guide: `docs/github_sync_guide.md`


Download Guide: `docs/download_guide.md`


Environment Usage Guide: `docs/environment_usage.md`
