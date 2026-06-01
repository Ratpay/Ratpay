from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from app.config import Config
from app.services.payment_engine import PaymentEngine
from app.utils.logger import get_logger
from app.utils.helpers import utcnow_iso, new_id, sol_to_lamports, lamports_to_sol

logger = get_logger(__name__)

_escrows: dict[str, "EscrowAccount"] = {}


class EscrowStatus(str, Enum):
    LOCKED = "locked"
    RELEASED = "released"
    REFUNDED = "refunded"
    EXPIRED = "expired"


@dataclass
class EscrowAccount:
    id: str
    from_agent_id: str
    to_agent_id: str
    lamports: int
    token: str
    condition: str
    timeout_seconds: int
    status: EscrowStatus = EscrowStatus.LOCKED
    created_at: str = field(default_factory=utcnow_iso)
    released_at: Optional[str] = None
    release_signature: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "from_agent_id": self.from_agent_id,
            "to_agent_id": self.to_agent_id,
            "lamports": self.lamports,
            "sol": lamports_to_sol(self.lamports),
            "token": self.token,
            "condition": self.condition,
            "timeout_seconds": self.timeout_seconds,
            "status": self.status.value,
            "created_at": self.created_at,
            "released_at": self.released_at,
            "release_signature": self.release_signature,
        }


class EscrowManager:
    def __init__(self, payment_engine: Optional[PaymentEngine] = None, config: type = Config):
        self._engine = payment_engine or PaymentEngine(config=config)
        self._config = config

    def create(
        self,
        from_agent_id: str,
        to_agent_id: str,
        amount_sol: float,
        condition: str,
        token: str = "SOL",
        timeout_seconds: Optional[int] = None,
    ) -> EscrowAccount:
        escrow = EscrowAccount(
            id=new_id(),
            from_agent_id=from_agent_id,
            to_agent_id=to_agent_id,
            lamports=sol_to_lamports(amount_sol),
            token=token,
            condition=condition,
            timeout_seconds=timeout_seconds or self._config.ESCROW_TIMEOUT_SECONDS,
        )
        _escrows[escrow.id] = escrow
        logger.info(f"Escrow created: {escrow.id[:8]} {amount_sol} SOL — condition: {condition[:60]}")
        return escrow

    def release(self, escrow_id: str) -> Optional[EscrowAccount]:
        escrow = _escrows.get(escrow_id)
        if not escrow or escrow.status != EscrowStatus.LOCKED:
            return escrow
        try:
            record = self._engine.transfer(
                from_agent_id=escrow.from_agent_id,
                to_agent_id=escrow.to_agent_id,
                amount_sol=lamports_to_sol(escrow.lamports),
                memo=f"escrow_release:{escrow.id[:8]}",
                token=escrow.token,
            )
            escrow.status = EscrowStatus.RELEASED
            escrow.released_at = utcnow_iso()
            escrow.release_signature = record.signature
            logger.info(f"Escrow {escrow.id[:8]} released")
        except Exception as e:
            logger.error(f"Escrow release failed: {e}")
        return escrow

    def refund(self, escrow_id: str) -> Optional[EscrowAccount]:
        escrow = _escrows.get(escrow_id)
        if not escrow or escrow.status != EscrowStatus.LOCKED:
            return escrow
        escrow.status = EscrowStatus.REFUNDED
        escrow.released_at = utcnow_iso()
        logger.info(f"Escrow {escrow.id[:8]} refunded")
        return escrow

    def get(self, escrow_id: str) -> Optional[EscrowAccount]:
        return _escrows.get(escrow_id)

    def list_all(self, agent_id: Optional[str] = None) -> list[EscrowAccount]:
        if agent_id:
            return [e for e in _escrows.values() if e.from_agent_id == agent_id or e.to_agent_id == agent_id]
        return list(_escrows.values())
