import json

from snappos_engine.connectors.edgar import EdgarConfig, EdgarConnector


class DummyResponse:
    def __init__(self, payload: str):
        self._payload = payload.encode("utf-8")

    def read(self):
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def test_edgar_connector_maps_forms_to_events(monkeypatch):
    payload = {
        "filings": {
            "recent": {
                "form": ["10-K", "8-K", "S-3"],
                "filingDate": ["2026-01-01", "2026-01-15", "2026-02-01"],
            }
        }
    }

    def fake_urlopen(req, timeout=10):
        return DummyResponse(json.dumps(payload))

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)

    connector = EdgarConnector(EdgarConfig(user_agent="Test/1.0 test@example.com"))
    events = connector.latest_events("0000320193")

    assert events[0].event_type == "annual_results"
    assert events[1].event_type == "material_event"
    assert events[2].event_type == "financing_risk"
