import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from app.config import Config
from app.services.solana_client import SolanaClient, TransactionResult
from app.services.agent_wallet import AgentWalletManager
from app.utils.logger import get_logger
from app.utils.helpers import utcnow_iso, new_id, sol_to_lamports, lamports_to_sol, format_sol
from app.utils.rate_limiter import payment_limiter

logger = get_logger(__name__)

_ledger: list["PaymentRecord"] = []


class PaymentStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class PaymentType(str, Enum):
    TRANSFER = "transfer"
    STREAM = "stream"
    ESCROW = "escrow"
    BATCH = "batch"


@dataclass
class PaymentRecord:
    id: str
    payment_type: PaymentType
    from_agent_id: str
    to_agent_id: str
    lamports: int
    token: str
    status: PaymentStatus
    signature: Optional[str] = None
    memo: str = ""
    created_at: str = field(default_factory=utcnow_iso)
    confirmed_at: Optional[str] = None
    error: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "payment_type": self.payment_type.value,
            "from_agent_id": self.from_agent_id,
            "to_agent_id": self.to_agent_id,
            "lamports": self.lamports,
            "sol": lamports_to_sol(self.lamports),
            "token": self.token,
            "status": self.status.value,
            "signature": self.signature,
            "memo": self.memo,
            "created_at": self.created_at,
            "confirmed_at": self.confirmed_at,
            "error": self.error,
        }


class PaymentEngine:
    def __init__(
        self,
        wallet_manager: Optional[AgentWalletManager] = None,
        solana_client: Optional[SolanaClient] = None,
        config: type = Config,
    ):
        self._config = config
        self._client = solana_client or SolanaClient(config)
        self._wallets = wallet_manager or AgentWalletManager(self._client, config)

    def transfer(
        self,
        from_agent_id: str,
        to_agent_id: str,
        amount_sol: float,
        memo: str = "",
        token: str = "SOL",
    ) -> PaymentRecord:
        lamports = sol_to_lamports(amount_sol)
        self._validate_payment(from_agent_id, to_agent_id, lamports)

        record = PaymentRecord(
            id=new_id(),
            payment_type=PaymentType.TRANSFER,
            from_agent_id=from_agent_id,
            to_agent_id=to_agent_id,
            lamports=lamports,
            token=token,
            status=PaymentStatus.PENDING,
            memo=memo,
        )
        _ledger.append(record)

        payment_limiter.acquire()
        from_wallet = self._wallets.get(from_agent_id)
        to_wallet = self._wallets.get(to_agent_id)

        try:
            result: TransactionResult = self._client.simulate_transfer(
                from_wallet.pubkey, to_wallet.pubkey, lamports
            )
            if result.success:
                record.status = PaymentStatus.CONFIRMED
                record.signature = result.signature
                record.confirmed_at = utcnow_iso()
                self._wallets.record_sent(from_agent_id, lamports)
                self._wallets.record_received(to_agent_id, lamports)
                logger.info(
                    f"Transfer confirmed: {format_sol(lamports)} "
                    f"{from_agent_id[:8]}→{to_agent_id[:8]} sig={result.signature[:12]}..."
                )
            else:
                record.status = PaymentStatus.FAILED
                record.error = result.error
        except Exception as e:
            record.status = PaymentStatus.FAILED
            record.error = str(e)
            logger.error(f"Transfer failed: {e}")

        return record

    def batch_transfer(
        self,
        from_agent_id: str,
        recipients: list[dict],  # [{"agent_id": ..., "amount_sol": ...}]
        memo: str = "",
    ) -> list[PaymentRecord]:
        records = []
        for r in recipients:
            rec = self.transfer(
                from_agent_id=from_agent_id,
                to_agent_id=r["agent_id"],
                amount_sol=r["amount_sol"],
                memo=memo,
            )
            records.append(rec)
        return records

    def get_ledger(self, limit: int = 50, agent_id: Optional[str] = None) -> list[PaymentRecord]:
        data = _ledger
        if agent_id:
            data = [r for r in data if r.from_agent_id == agent_id or r.to_agent_id == agent_id]
        return list(reversed(data))[:limit]

    def get_payment(self, payment_id: str) -> Optional[PaymentRecord]:
        return next((r for r in _ledger if r.id == payment_id), None)

    def _validate_payment(self, from_id: str, to_id: str, lamports: int) -> None:
        if not self._wallets.get(from_id):
            raise ValueError(f"From agent not found: {from_id}")
        if not self._wallets.get(to_id):
            raise ValueError(f"To agent not found: {to_id}")
        max_lamports = sol_to_lamports(self._config.MAX_PAYMENT_SOL)
        if lamports > max_lamports:
            raise ValueError(f"Amount exceeds max ({self._config.MAX_PAYMENT_SOL} SOL)")
        if lamports < self._config.MIN_PAYMENT_LAMPORTS:
            raise ValueError(f"Amount below minimum ({self._config.MIN_PAYMENT_LAMPORTS} lamports)")
