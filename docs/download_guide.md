# Download / Export Guide

Ja — du kannst das Projekt komplett herunterladen.

## Option A: Source Snapshot (ohne Git-Historie)

```bash
bash scripts/export_bundle.sh
```

Erzeugt:
- `dist/snappos-jackpot-engine.tar.gz`

Diese Datei kannst du direkt herunterladen/kopieren.

## Option B: Full Git History (mit Commits)

Dasselbe Script erzeugt zusätzlich:
- `dist/snappos-jackpot-engine.bundle`

Auf einem anderen Rechner importieren:

```bash
git clone snappos-jackpot-engine.bundle repo
cd repo
git checkout work
```

## Option C: Direkt über GitHub

Sobald die Änderungen gepusht sind:
- GitHub -> Code -> Download ZIP

Wenn GitHub noch nicht aktuell ist, zuerst die Schritte aus
`docs/github_sync_guide.md` ausführen.
