from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass
class SecurityIdentity:
    ticker: str
    figi: str
    isin: str
    primary_exchange: str
    currency: str


@dataclass
class FilingEvent:
    event_type: str
    raw_fact: str
    source_rank: int
    ambiguity_level: float


class IdentityConnector(Protocol):
    def resolve(self, ticker: str) -> SecurityIdentity: ...


class FilingConnector(Protocol):
    def latest_events(self, ticker: str) -> list[FilingEvent]: ...
