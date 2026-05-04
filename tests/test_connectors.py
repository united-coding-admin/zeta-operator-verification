from snappos_engine.connectors import MockFilingConnector, MockIdentityConnector


def test_mock_identity_connector():
    connector = MockIdentityConnector()
    identity = connector.resolve("OKLO")
    assert identity.figi.startswith("BBGMOCK")
    assert identity.primary_exchange == "NASDAQ"


def test_mock_filing_connector():
    connector = MockFilingConnector()
    events = connector.latest_events("OKLO")
    assert len(events) == 1
    assert events[0].event_type == "filing_update"
