import uuid
from datetime import datetime, timezone
from typing import Any


def utcnow() -> datetime:
    return datetime.now(tz=timezone.utc)


def utcnow_iso() -> str:
    return utcnow().isoformat()


def new_id() -> str:
    return str(uuid.uuid4())


def lamports_to_sol(lamports: int) -> float:
    return lamports / 1_000_000_000


def sol_to_lamports(sol: float) -> int:
    return int(sol * 1_000_000_000)


def format_sol(lamports: int, decimals: int = 6) -> str:
    return f"◎{lamports_to_sol(lamports):.{decimals}f}"


def short_pubkey(pubkey: str) -> str:
    if len(pubkey) < 10:
        return pubkey
    return f"{pubkey[:4]}...{pubkey[-4:]}"


def safe_div(num: float, den: float, default: float = 0.0) -> float:
    return default if den == 0 else num / den


def trim_context(text: str, max_tokens: int = 4000) -> str:
    max_chars = max_tokens * 4
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n...[truncated]"


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))
