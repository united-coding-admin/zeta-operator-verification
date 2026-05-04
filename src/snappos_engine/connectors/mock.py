from __future__ import annotations

from .base import FilingConnector, FilingEvent, IdentityConnector, SecurityIdentity


class MockIdentityConnector(IdentityConnector):
    def resolve(self, ticker: str) -> SecurityIdentity:
        return SecurityIdentity(
            ticker=ticker,
            figi=f"BBGMOCK{ticker}",
            isin=f"US{ticker:0<10}"[:12],
            primary_exchange="NASDAQ",
            currency="USD",
        )


class MockFilingConnector(FilingConnector):
    def latest_events(self, ticker: str) -> list[FilingEvent]:
        return [
            FilingEvent(
                event_type="filing_update",
                raw_fact=f"{ticker} filed updated guidance",
                source_rank=1,
                ambiguity_level=0.2,
            )
        ]
