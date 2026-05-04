import pytest

from snappos_engine.resilience import CircuitBreaker


def test_circuit_breaker_opens_after_threshold():
    b = CircuitBreaker(failure_threshold=2, reset_timeout_sec=100)
    b.record_failure()
    b.record_failure()
    with pytest.raises(RuntimeError):
        b.guard()


def test_circuit_breaker_resets_on_success():
    b = CircuitBreaker(failure_threshold=2, reset_timeout_sec=100)
    b.record_failure()
    b.record_success()
    b.guard()  # should not raise
