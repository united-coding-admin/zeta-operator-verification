import json

from snappos_engine.connectors.openfigi import OpenFIGIConnector


class DummyResponse:
    def __init__(self, payload: str):
        self._payload = payload.encode("utf-8")

    def read(self):
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def test_openfigi_connector_parses_identity(monkeypatch):
    payload = json.dumps(
        [
            {
                "data": [
                    {
                        "figi": "BBG000BLNNH6",
                        "securityType2": "US1234567890",
                        "exchCode": "US",
                        "currency": "USD",
                    }
                ]
            }
        ]
    )

    def fake_urlopen(req, timeout=10):
        return DummyResponse(payload)

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)

    connector = OpenFIGIConnector(api_key="x", max_retries=0)
    identity = connector.resolve("AAPL")

    assert identity.figi == "BBG000BLNNH6"
    assert identity.currency == "USD"
