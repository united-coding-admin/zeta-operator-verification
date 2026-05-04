from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import asdict

from ..resilience import CircuitBreaker
from .base import IdentityConnector, SecurityIdentity


class OpenFIGIConnector(IdentityConnector):
    def __init__(self, api_key: str | None = None, timeout: float = 10.0, max_retries: int = 2) -> None:
        self.api_key = api_key
        self.timeout = timeout
        self.max_retries = max_retries
        self.breaker = CircuitBreaker(failure_threshold=3, reset_timeout_sec=30)

    def resolve(self, ticker: str) -> SecurityIdentity:
        self.breaker.guard()
        payload = [{"idType": "TICKER", "idValue": ticker}]
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request("https://api.openfigi.com/v3/mapping", data=data, method="POST")
        req.add_header("Content-Type", "application/json")
        if self.api_key:
            req.add_header("X-OPENFIGI-APIKEY", self.api_key)

        body = self._request_with_retry(req)
        self.breaker.record_success()
        parsed = json.loads(body)
        if not parsed or not parsed[0].get("data"):
            raise ValueError(f"No FIGI mapping found for ticker={ticker}")

        best = parsed[0]["data"][0]
        return SecurityIdentity(
            ticker=ticker,
            figi=best.get("figi", ""),
            isin=best.get("securityType2", ""),
            primary_exchange=best.get("exchCode", ""),
            currency=best.get("currency", ""),
        )

    def _request_with_retry(self, req: urllib.request.Request) -> str:
        attempts = 0
        while True:
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    return resp.read().decode("utf-8")
            except urllib.error.HTTPError as e:
                self.breaker.record_failure()
                if e.code in (429, 500, 502, 503, 504) and attempts < self.max_retries:
                    attempts += 1
                    time.sleep(0.4 * attempts)
                    continue
                raise
            except urllib.error.URLError:
                self.breaker.record_failure()
                if attempts < self.max_retries:
                    attempts += 1
                    time.sleep(0.4 * attempts)
                    continue
                raise
