from dataclasses import dataclass, field
from typing import Optional
from app.utils.helpers import utcnow_iso, lamports_to_sol


@dataclass
class PaymentSummary:
    total_payments: int
    total_volume_lamports: int
    confirmed: int
    failed: int
    pending: int

    @property
    def total_volume_sol(self) -> float:
        return lamports_to_sol(self.total_volume_lamports)

    def to_dict(self) -> dict:
        return {
            "total_payments": self.total_payments,
            "total_volume_lamports": self.total_volume_lamports,
            "total_volume_sol": self.total_volume_sol,
            "confirmed": self.confirmed,
            "failed": self.failed,
            "pending": self.pending,
        }
