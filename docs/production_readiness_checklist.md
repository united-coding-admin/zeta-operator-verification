# SnapOS Produktions-Readiness Checklist (kritisch)

## 1) Governance / Safety (P0)
- [ ] Keine stillen Empfehlungen: nur erlaubte Decision-States
- [ ] Fail-close bei fehlenden/konfliktären Daten zwingend
- [ ] Human-Override nur mit Pflichtbegründung und Audit-Log
- [ ] Decision-Policy versioniert (Regeländerungen nachvollziehbar)

## 2) Data Contracts & Quality (P0)
- [ ] Harte Schemas für alle Intake-Payloads (Version + Validation)
- [ ] Source-Hierarchy erzwungen (Tier1>Tier2>Tier3)
- [ ] Unknown-Event/Unknown-State Quoten überwacht
- [ ] CIK/Ticker/FIGI Mapping Drift Detection

## 3) Reliability / Resilience (P0)
- [ ] Connector Circuit-Breaker
- [ ] Retry + Backoff + Timeout Budgets
- [ ] Dead-letter Queue für fehlerhafte Jobs
- [ ] Idempotente Batch-Runs (kein Double-Write)

## 4) Observability (P0)
- [ ] Strukturierte Logs mit Correlation-ID je Titel/Run
- [ ] Metrics: decision_dist, escalation_rate, unknown_ratio, drift_types
- [ ] Alerts bei Anomalien (z. B. Escalate-Rate-Spike)
- [ ] Daily/Weekly Ops-Report

## 5) Security & Compliance (P0)
- [ ] Secrets nie im Repo (nur ENV/Secret Manager)
- [ ] API-Nutzungsbedingungen je Anbieter geprüft
- [ ] PII/Contact-Daten im SEC User-Agent compliant
- [ ] Zugriff auf DB/Exports rollenbasiert

## 6) UX / Operator Fitness (P1)
- [ ] 10s-Test: "Was ist es? Darf es durch? Warum?"
- [ ] Escalate/Unknown gleich sichtbar wie Pass
- [ ] Rejected Alternatives + Drift Alerts prominent
- [ ] Thesis-Version-Diffs im UI klickbar

## 7) Model Risk / Strategy Risk (P1)
- [ ] Baseline-Reject-Rate definiert (z. B. hoch ist gesund)
- [ ] Backtests nur als Plausibilität, nicht als Wahrheitsersatz
- [ ] Regelmäßig adversarial review (gezielt Thesen brechen)
- [ ] Trennung Struktur vs Entry in allen Flows erzwungen

## 8) Operations (P1)
- [ ] Geplanter Scheduler (z. B. täglich 06:00 UTC)
- [ ] Run-Recovery-Playbook dokumentiert
- [ ] Daten-Retention + Archivierung definiert
- [ ] Reproduzierbare Snapshot-Exports (Markdown/PDF)

## 9) Definition of Production Ready
System gilt als produktionsreif, wenn:
1. P0-Punkte vollständig erfüllt sind
2. 30 Tage stabiler Betrieb ohne kritische Daten-/Policy-Verstöße
3. Escalation-Workflow durch Team gelebter Prozess ist
4. UI-Entscheidungsraum auditierbar und reproduzierbar bleibt
