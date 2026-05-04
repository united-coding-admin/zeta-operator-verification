# GitHub Sync Guide (warum du die Dateien dort noch nicht siehst)

Aktueller Zustand in dieser Umgebung:
- Es gibt **kein konfiguriertes Remote** (`git remote -v` ist leer).
- Änderungen sind lokal committed, aber nicht auf GitHub gepusht.

## Was du lokal ausführen musst

## 1) Remote setzen (falls noch nicht gesetzt)

```bash
git remote add origin https://github.com/<ORG_OR_USER>/zeta-operator-verification.git
```

Oder bei SSH:

```bash
git remote add origin git@github.com:<ORG_OR_USER>/zeta-operator-verification.git
```

## 2) Branch pushen

```bash
git push -u origin work
```

## 3) Falls Branch geschützt / PR-Flow

```bash
git checkout -b feature/snappos-mvp
git push -u origin feature/snappos-mvp
```

Dann auf GitHub PR erstellen.

## 4) Schnell prüfen

```bash
git remote -v
git branch --show-current
git log --oneline -n 10
```

## Typische Ursachen, warum GitHub "nichts zeigt"
- Remote fehlt
- Falscher Branch auf GitHub angesehen (z. B. `main` statt `work`)
- Push auf privaten Fork statt Upstream
- Push wegen fehlender Rechte/Token fehlgeschlagen
