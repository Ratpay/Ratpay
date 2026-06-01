import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.utils.helpers import (
    lamports_to_sol, sol_to_lamports, format_sol,
    short_pubkey, safe_div, trim_context, clamp, new_id,
)
from app.utils.cache import TTLCache
from app.utils.rate_limiter import RateLimiter, SlidingWindowLimiter


def test_lamports_sol_roundtrip():
    assert sol_to_lamports(1.0) == 1_000_000_000
    assert lamports_to_sol(1_000_000_000) == 1.0

def test_lamports_to_sol_partial():
    assert abs(lamports_to_sol(500_000_000) - 0.5) < 1e-9

def test_format_sol():
    s = format_sol(1_000_000_000)
    assert "◎" in s and "1.000000" in s

def test_short_pubkey():
    pk = "AbCdEfGhIjKlMnOpQrStUvWxYz123456789012345678"
    result = short_pubkey(pk)
    assert result.startswith("AbCd")
    assert result.endswith("5678")
    assert "..." in result

def test_safe_div():
    assert safe_div(10, 2) == 5.0
    assert safe_div(10, 0) == 0.0
    assert safe_div(10, 0, default=-1) == -1.0

def test_trim_context_passthrough():
    t = "short text"
    assert trim_context(t, max_tokens=1000) == t

def test_trim_context_cuts():
    t = "x" * 20000
    result = trim_context(t, max_tokens=100)
    assert len(result) < len(t)
    assert "[truncated]" in result

def test_clamp():
    assert clamp(5, 0, 1) == 1.0
    assert clamp(-1, 0, 1) == 0.0
    assert clamp(0.5, 0, 1) == 0.5

def test_new_id_unique():
    ids = {new_id() for _ in range(100)}
    assert len(ids) == 100

def test_ttl_cache():
    c = TTLCache(ttl=60)
    c.set("k", "v")
    assert c.get("k") == "v"
    c.delete("k")
    assert c.get("k") is None

def test_ttl_cache_expiry():
    import time
    c = TTLCache(ttl=1)
    c.set("k", "v", ttl=0.01)
    time.sleep(0.05)
    assert c.get("k") is None

def test_rate_limiter():
    r = RateLimiter(calls_per_second=100, burst=5)
    assert r.acquire(timeout=1.0) is True

def test_sliding_window():
    s = SlidingWindowLimiter(max_calls=2, window_seconds=60)
    assert s.acquire() is True
    assert s.acquire() is True
    assert s.acquire() is False
