import os
import uuid
import json
import secrets
from dataclasses import dataclass, field
from typing import Optional

from app.config import Config
from app.services.solana_client import SolanaClient
from app.utils.logger import get_logger
from app.utils.helpers import utcnow_iso, new_id, short_pubkey, format_sol
from app.utils.cache import agent_cache

logger = get_logger(__name__)

# In-memory registry — swap for a DB in production
_registry: dict[str, "AgentWallet"] = {}


@dataclass
class AgentWallet:
    id: str
    name: str
    pubkey: str
    description: str = ""
    tags: list[str] = field(default_factory=list)
    created_at: str = field(default_factory=utcnow_iso)
    total_received_lamports: int = 0
    total_sent_lamports: int = 0
    tx_count: int = 0

    def to_dict(self, include_balance: bool = False) -> dict:
        d = {
            "id": self.id,
            "name": self.name,
            "pubkey": self.pubkey,
            "pubkey_short": short_pubkey(self.pubkey),
            "description": self.description,
            "tags": self.tags,
            "created_at": self.created_at,
            "total_received_lamports": self.total_received_lamports,
            "total_sent_lamports": self.total_sent_lamports,
            "tx_count": self.tx_count,
        }
        return d


class AgentWalletManager:
    def __init__(self, solana_client: Optional[SolanaClient] = None, config: type = Config):
        self._client = solana_client or SolanaClient(config)
        self._config = config

    def register(self, name: str, description: str = "", tags: list[str] = None) -> AgentWallet:
        if len(_registry) >= self._config.MAX_AGENTS:
            raise ValueError(f"Agent registry full (max {self._config.MAX_AGENTS})")

        # Stub keypair — replace with solders keypair generation
        fake_pubkey = secrets.token_bytes(32).hex()[:44]
        wallet = AgentWallet(
            id=new_id(),
            name=name,
            pubkey=fake_pubkey,
            description=description,
            tags=tags or [],
        )
        _registry[wallet.id] = wallet
        logger.info(f"Registered agent [{name}] pubkey={short_pubkey(fake_pubkey)}")
        return wallet

    def get(self, agent_id: str) -> Optional[AgentWallet]:
        return _registry.get(agent_id)

    def get_by_name(self, name: str) -> Optional[AgentWallet]:
        return next((w for w in _registry.values() if w.name == name), None)

    def list_all(self) -> list[AgentWallet]:
        return list(_registry.values())

    def get_balance(self, agent_id: str) -> Optional[dict]:
        wallet = self.get(agent_id)
        if not wallet:
            return None
        try:
            bal = self._client.get_balance(wallet.pubkey)
            return {"agent_id": agent_id, "pubkey": wallet.pubkey, "lamports": bal.lamports, "sol": bal.sol}
        except Exception as e:
            logger.warning(f"Balance fetch failed for {agent_id}: {e}")
            return {"agent_id": agent_id, "pubkey": wallet.pubkey, "lamports": 0, "sol": 0.0}

    def record_sent(self, agent_id: str, lamports: int) -> None:
        if w := _registry.get(agent_id):
            w.total_sent_lamports += lamports
            w.tx_count += 1

    def record_received(self, agent_id: str, lamports: int) -> None:
        if w := _registry.get(agent_id):
            w.total_received_lamports += lamports
            w.tx_count += 1
