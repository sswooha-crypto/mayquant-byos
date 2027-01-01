#!/usr/bin/env python3
"""Free sample module from MayQuant Safety Kit:
Thread-safe TokenBucket rate limiter & HTTP 429/418 Retry-After exponential backoff.

Python 3.10+ standard library only (zero external packages).
Disclaimer: Pure IT execution infrastructure example. No investment advice or signals.
"""
from __future__ import annotations

from dataclasses import dataclass
import random
import threading
import time
from typing import Callable


@dataclass(frozen=True)
class RateLimitDecision:
    allowed: bool
    wait_seconds: float
    remaining_tokens: float


class TokenBucket:
    """Thread-safe token bucket matching exchange API weight limits."""

    def __init__(
        self,
        capacity: float,
        refill_per_second: float,
        *,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if capacity <= 0 or refill_per_second <= 0:
            raise ValueError("capacity and refill_per_second must be positive")
        self.capacity = float(capacity)
        self.refill_per_second = float(refill_per_second)
        self._tokens = float(capacity)
        self._clock = clock
        self._last_refill = clock()
        self._lock = threading.Lock()

    def _refill(self, now: float) -> None:
        elapsed = max(0.0, now - self._last_refill)
        if elapsed > 0:
            self._tokens = min(self.capacity, self._tokens + elapsed * self.refill_per_second)
            self._last_refill = now

    def try_acquire(self, weight: float = 1.0) -> RateLimitDecision:
        if weight <= 0:
            raise ValueError("weight must be positive")
        if weight > self.capacity:
            raise ValueError(f"weight ({weight}) exceeds bucket capacity ({self.capacity})")
        with self._lock:
            now = self._clock()
            self._refill(now)
            if self._tokens >= weight:
                self._tokens -= weight
                return RateLimitDecision(True, 0.0, self._tokens)
            deficit = weight - self._tokens
            return RateLimitDecision(False, deficit / self.refill_per_second, self._tokens)


def compute_retry_delay(
    status_code: int,
    retry_after: str | float | None,
    attempt: int,
    *,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    jitter_ratio: float = 0.25,
    rng: random.Random | None = None,
) -> float:
    """Compute safe wait delay (seconds) for HTTP 429 / 418 / 5xx responses.

    - Respects `Retry-After` numeric seconds when present and positive.
    - Adds a small safety buffer on HTTP 418 (IP ban cooldown) to avoid re-banning.
    - Falls back to capped exponential backoff with positive jitter.
    """
    if attempt < 0:
        raise ValueError("attempt must be >= 0")

    header_wait = 0.0
    if retry_after is not None:
        try:
            parsed = float(str(retry_after).strip())
            if parsed > 0:
                header_wait = parsed
        except ValueError:
            header_wait = 0.0

    if header_wait > 0:
        return header_wait + (2.0 if status_code == 418 else 0.25)

    exp = min(max_delay, base_delay * (2 ** attempt))
    if status_code == 418:
        exp = max(exp, min(max_delay, 30.0))
    if jitter_ratio <= 0:
        return exp
    gen = rng if rng is not None else random
    return min(max_delay, exp + gen.uniform(0.0, exp * jitter_ratio))


def run_self_test() -> None:
    fake_now = [100.0]
    bucket = TokenBucket(capacity=10.0, refill_per_second=2.0, clock=lambda: fake_now[0])

    # Consume 6 -> 4 remaining
    d1 = bucket.try_acquire(6)
    assert d1.allowed and abs(d1.remaining_tokens - 4.0) < 1e-9

    # Request 6 -> blocked, needs 1.0s wait
    d2 = bucket.try_acquire(6)
    assert (not d2.allowed) and abs(d2.wait_seconds - 1.0) < 1e-9

    # Advance 1.5s -> 7.0 tokens -> request 6 succeeds with 1.0 left
    fake_now[0] += 1.5
    d3 = bucket.try_acquire(6)
    assert d3.allowed and abs(d3.remaining_tokens - 1.0) < 1e-9

    # Retry-After honored strictly
    assert abs(compute_retry_delay(429, "7", attempt=0) - 7.25) < 1e-9
    assert abs(compute_retry_delay(418, "120", attempt=2) - 122.0) < 1e-9

    # Fallback exponential backoff bounded by max_delay
    r = random.Random(42)
    delay_429 = compute_retry_delay(429, None, attempt=3, base_delay=1.0, max_delay=60.0, rng=r)
    assert 8.0 <= delay_429 <= 10.0
    delay_418 = compute_retry_delay(418, None, attempt=0, base_delay=1.0, max_delay=60.0, jitter_ratio=0.0)
    assert abs(delay_418 - 30.0) < 1e-9

    print("ALL_SAMPLE_CHECKS_PASS")


if __name__ == "__main__":
    run_self_test()
