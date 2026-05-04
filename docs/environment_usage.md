# Wie du in dieser Umgebung Befehle eingibst

Wenn du hier im Chat bist, kannst du **nicht direkt selbst im Container tippen** wie in einem Terminalfenster.

## So funktioniert es stattdessen

1. Du schreibst mir den Befehl, den ich ausführen soll.
2. Ich führe ihn im verbundenen Container aus.
3. Ich sende dir die Ausgabe zurück.

Beispiel:
- Du: `Bitte führe aus: pytest -q`
- Ich: führe den Befehl aus und poste das Ergebnis.

---

## Typische Befehle, die ich für dich ausführen kann

```bash
pwd
git status
pytest -q
PYTHONPATH=src python -m snappos_engine.cli --input data/sample_companies.json
PYTHONPATH=src python -m snappos_engine.cli --input data/sample_companies.json --export-control-room frontend/control_room.json
bash scripts/export_bundle.sh
```

---

## Wenn du lokal auf deinem Rechner arbeiten willst

Dann brauchst du eine eigene Shell (Terminal/PowerShell) und ein lokales Clone des Repos.
Die Dateien für den Download/Export sind hier dokumentiert:
- `docs/download_guide.md`
- `docs/github_sync_guide.md`
