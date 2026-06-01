import base64
import json
from dataclasses import dataclass
from typing import Optional

import httpx

from app.config import Config
from app.utils.logger import get_logger
from app.utils.retry import retry
from app.utils.cache import balance_cache, tx_cache
from app.utils.rate_limiter import rpc_limiter
from app.utils.helpers import lamports_to_sol, sol_to_lamports

logger = get_logger(__name__)


@dataclass
class AccountBalance:
    pubkey: str
    lamports: int
    sol: float


@dataclass
class TransactionResult:
    signature: str
    success: bool
    error: Optional[str] = None
    slot: Optional[int] = None


class SolanaClient:
    def __init__(self, config: type = Config):
        self._rpc = config.HELIUS_RPC_URL or config.SOLANA_RPC_URL
        self._http = httpx.Client(timeout=20.0)

    def close(self) -> None:
        self._http.close()

    def _rpc_call(self, method: str, params: list) -> dict:
        rpc_limiter.acquire()
        resp = self._http.post(
            self._rpc,
            json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
        )
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            raise RuntimeError(f"RPC error: {data['error']}")
        return data.get("result", {})

    @retry(max_attempts=3, delay=1.0)
    def get_balance(self, pubkey: str) -> AccountBalance:
        cache_key = f"balance:{pubkey}"
        cached = balance_cache.get(cache_key)
        if cached:
            return cached
        result = self._rpc_call("getBalance", [pubkey])
        lamports = result.get("value", 0)
        bal = AccountBalance(pubkey=pubkey, lamports=lamports, sol=lamports_to_sol(lamports))
        balance_cache.set(cache_key, bal)
        return bal

    @retry(max_attempts=3, delay=1.0)
    def get_transaction(self, signature: str) -> Optional[dict]:
        cache_key = f"tx:{signature}"
        cached = tx_cache.get(cache_key)
        if cached:
            return cached
        result = self._rpc_call("getTransaction", [signature, {"encoding": "json", "maxSupportedTransactionVersion": 0}])
        if result:
            tx_cache.set(cache_key, result)
        return result

    @retry(max_attempts=2, delay=0.5)
    def get_slot(self) -> int:
        return self._rpc_call("getSlot", [])

    @retry(max_attempts=2, delay=1.0)
    def get_token_accounts(self, pubkey: str) -> list[dict]:
        result = self._rpc_call(
            "getTokenAccountsByOwner",
            [pubkey, {"programId": "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"}, {"encoding": "jsonParsed"}],
        )
        return result.get("value", [])

    def simulate_transfer(self, from_pubkey: str, to_pubkey: str, lamports: int) -> TransactionResult:
        """
        Stub — in production this builds and sends a real Solana transfer instruction.
        Replace with solders/solana-py SDK call.
        """
        logger.info(f"SIMULATE transfer {lamports} lamports {from_pubkey[:8]}→{to_pubkey[:8]}")
        import uuid
        return TransactionResult(
            signature=str(uuid.uuid4()).replace("-", "")[:88],
            success=True,
            slot=self.get_slot(),
        )
