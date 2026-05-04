from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass
class CircuitBreakerState:
    failure_count: int = 0
    opened_at: float | None = None


class CircuitBreaker:
    def __init__(self, failure_threshold: int = 3, reset_timeout_sec: float = 30.0) -> None:
        self.failure_threshold = failure_threshold
        self.reset_timeout_sec = reset_timeout_sec
        self.state = CircuitBreakerState()

    def can_execute(self) -> bool:
        if self.state.opened_at is None:
            return True
        if (time.time() - self.state.opened_at) >= self.reset_timeout_sec:
            self.state.opened_at = None
            self.state.failure_count = 0
            return True
        return False

    def record_success(self) -> None:
        self.state.failure_count = 0
        self.state.opened_at = None

    def record_failure(self) -> None:
        self.state.failure_count += 1
        if self.state.failure_count >= self.failure_threshold:
            self.state.opened_at = time.time()

    def guard(self) -> None:
        if not self.can_execute():
            raise RuntimeError("Circuit breaker open")
