import time
import threading
from collections import deque
from typing import Optional


class RateLimiter:
    def __init__(self, calls_per_second: float = 5.0, burst: int = 10):
        self._rate = calls_per_second
        self._burst = burst
        self._tokens = float(burst)
        self._last_refill = time.monotonic()
        self._lock = threading.Lock()

    def acquire(self, timeout: Optional[float] = 30.0) -> bool:
        deadline = time.monotonic() + (timeout or 0)
        while True:
            with self._lock:
                self._refill()
                if self._tokens >= 1.0:
                    self._tokens -= 1.0
                    return True
                wait = (1.0 - self._tokens) / self._rate
            if timeout is not None and time.monotonic() + wait > deadline:
                return False
            time.sleep(min(wait, 0.1))

    def _refill(self) -> None:
        now = time.monotonic()
        self._tokens = min(self._burst, self._tokens + (now - self._last_refill) * self._rate)
        self._last_refill = now


class SlidingWindowLimiter:
    def __init__(self, max_calls: int, window_seconds: float):
        self._max_calls = max_calls
        self._window = window_seconds
        self._timestamps: deque[float] = deque()
        self._lock = threading.Lock()

    def acquire(self) -> bool:
        with self._lock:
            now = time.monotonic()
            cutoff = now - self._window
            while self._timestamps and self._timestamps[0] < cutoff:
                self._timestamps.popleft()
            if len(self._timestamps) < self._max_calls:
                self._timestamps.append(now)
                return True
            return False

    def wait_and_acquire(self) -> None:
        while not self.acquire():
            time.sleep(0.05)


rpc_limiter = RateLimiter(calls_per_second=10.0, burst=20)
llm_limiter = RateLimiter(calls_per_second=2.0, burst=5)
payment_limiter = RateLimiter(calls_per_second=5.0, burst=10)
