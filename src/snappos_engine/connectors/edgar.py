from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass

from ..resilience import CircuitBreaker
from .base import FilingConnector, FilingEvent


@dataclass
class EdgarConfig:
    user_agent: str
    timeout: float = 10.0


class EdgarConnector(FilingConnector):
    """Fetches SEC submissions and translates recent forms into typed filing events."""

    def __init__(self, config: EdgarConfig) -> None:
        self.config = config
        self.breaker = CircuitBreaker(failure_threshold=3, reset_timeout_sec=30)

    def latest_events(self, cik: str) -> list[FilingEvent]:
        self.breaker.guard()
        normalized_cik = cik.zfill(10)
        url = f"https://data.sec.gov/submissions/CIK{normalized_cik}.json"
        req = urllib.request.Request(url, method="GET")
        req.add_header("User-Agent", self.config.user_agent)
        req.add_header("Accept", "application/json")

        try:
            with urllib.request.urlopen(req, timeout=self.config.timeout) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            self.breaker.record_success()
        except Exception:
            self.breaker.record_failure()
            raise

        forms = payload.get("filings", {}).get("recent", {}).get("form", [])
        filing_dates = payload.get("filings", {}).get("recent", {}).get("filingDate", [])
        events: list[FilingEvent] = []
        for idx, form in enumerate(forms[:10]):
            date = filing_dates[idx] if idx < len(filing_dates) else "unknown"
            event_type, ambiguity = self._map_form_to_event(form)
            events.append(
                FilingEvent(
                    event_type=event_type,
                    raw_fact=f"SEC form {form} filed on {date}",
                    source_rank=1,
                    ambiguity_level=ambiguity,
                )
            )
        return events

    @staticmethod
    def _map_form_to_event(form: str) -> tuple[str, float]:
        mapping = {
            "10-K": ("annual_results", 0.1),
            "10-Q": ("quarterly_results", 0.1),
            "8-K": ("material_event", 0.2),
            "S-3": ("financing_risk", 0.25),
            "424B5": ("financing_risk", 0.3),
        }
        return mapping.get(form, ("regulatory_event", 0.4))
