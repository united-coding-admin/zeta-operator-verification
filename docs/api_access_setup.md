# API-Zugänge einrichten (OpenFIGI, SEC EDGAR, optional Fundamentals/Market Data)

## 1) OpenFIGI (Instrument Identity)

**Plattform:** https://www.openfigi.com/api

### Registrierung
1. OpenFIGI API-Seite öffnen
2. API-Zugang beantragen / Account erstellen
3. API-Key erhalten

### Eintrag im System
Option A (empfohlen): Umgebungsvariable

```bash
export OPENFIGI_API_KEY="<dein_key>"
```

Option B: CLI-Flag

```bash
--openfigi-api-key "<dein_key>"
```

Verwendung:

```bash
PYTHONPATH=src python -m snappos_engine.cli --use-openfigi ...
```

---

## 2) SEC EDGAR (Filings)

**Plattform:** https://www.sec.gov/edgar/sec-api-documentation

SEC verlangt einen sauberen User-Agent mit Kontakt.

### Registrierung
- Kein klassischer API-Key nötig
- Aber du brauchst einen validen User-Agent mit Kontakt (z. B. Firma/Produkt + E-Mail)

### Eintrag im System
Option A (empfohlen): Umgebungsvariable

```bash
export SEC_USER_AGENT="SnapOSEngine/1.0 dein.name@firma.com"
```

Option B: CLI-Flag

```bash
--edgar-user-agent "SnapOSEngine/1.0 dein.name@firma.com"
```

Zusätzlich braucht die CLI ein Ticker->CIK Mapping (`--cik-map`).

Beispiel `data/cik_map.json` (Starterdatei im Repo vorhanden):

```json
{
  "AAPL": "0000320193",
  "MSFT": "0000789019",
  "NVDA": "0001045810"
}
```

---

## 3) Optional: Fundamentals/Insider/Market Data

Für das Zielbild sinnvoll (nicht zwingend im aktuellen MVP-Code):

- Intrinio (Fundamentals/Insider)
- Marktfeed-Anbieter für OHLCV/Liquidität (z. B. Polygon, Tiingo, Twelve Data)

Diese sind im aktuellen Code noch nicht als produktiver Connector integriert.

---

## 4) Wo wird was eingetragen?

### Bereits im Code unterstützt
- `OPENFIGI_API_KEY` -> `--openfigi-api-key` fallback in CLI
- `SEC_USER_AGENT` -> `--edgar-user-agent` fallback in CLI

Datei:
- `src/snappos_engine/cli.py`

### Laufbefehl E2E

```bash
PYTHONPATH=src python -m snappos_engine.cli \
  --input data/sample_companies.json \
  --use-openfigi \
  --use-edgar --cik-map data/cik_map.json \
  --persist --db data/snappos_engine.db \
  --export-control-room frontend/control_room.json
```

---

## 5) Schnell-Checkliste

- [ ] OPENFIGI_API_KEY gesetzt (oder Flag übergeben)
- [ ] SEC_USER_AGENT gesetzt (oder Flag übergeben)
- [ ] `data/cik_map.json` vorhanden
- [ ] `--persist` aktiv für Audit Trail
- [ ] `--export-control-room` aktiv für Frontend
