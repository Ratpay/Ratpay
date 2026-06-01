import threading
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from app.config import Config
from app.services.payment_engine import PaymentEngine, PaymentRecord
from app.utils.logger import get_logger
from app.utils.helpers import utcnow_iso, new_id, sol_to_lamports, lamports_to_sol

logger = get_logger(__name__)

_streams: dict[str, "PaymentStream"] = {}


class StreamStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


@dataclass
class PaymentStream:
    id: str
    from_agent_id: str
    to_agent_id: str
    rate_lamports_per_second: float
    total_budget_lamports: int
    token: str = "SOL"
    status: StreamStatus = StreamStatus.ACTIVE
    streamed_lamports: int = 0
    created_at: str = field(default_factory=utcnow_iso)
    started_at: Optional[str] = None
    ended_at: Optional[str] = None
    memo: str = ""

    @property
    def remaining_lamports(self) -> int:
        return max(0, self.total_budget_lamports - self.streamed_lamports)

    @property
    def completion_pct(self) -> float:
        if self.total_budget_lamports == 0:
            return 0.0
        return self.streamed_lamports / self.total_budget_lamports * 100

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "from_agent_id": self.from_agent_id,
            "to_agent_id": self.to_agent_id,
            "rate_lamports_per_second": self.rate_lamports_per_second,
            "rate_sol_per_second": lamports_to_sol(int(self.rate_lamports_per_second)),
            "total_budget_lamports": self.total_budget_lamports,
            "total_budget_sol": lamports_to_sol(self.total_budget_lamports),
            "streamed_lamports": self.streamed_lamports,
            "streamed_sol": lamports_to_sol(self.streamed_lamports),
            "remaining_lamports": self.remaining_lamports,
            "remaining_sol": lamports_to_sol(self.remaining_lamports),
            "completion_pct": self.completion_pct,
            "token": self.token,
            "status": self.status.value,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "ended_at": self.ended_at,
            "memo": self.memo,
        }


class StreamManager:
    def __init__(self, payment_engine: Optional[PaymentEngine] = None, config: type = Config):
        self._engine = payment_engine or PaymentEngine(config=config)
        self._config = config
        self._threads: dict[str, threading.Thread] = {}

    def create(
        self,
        from_agent_id: str,
        to_agent_id: str,
        rate_sol_per_second: float,
        budget_sol: float,
        memo: str = "",
        token: str = "SOL",
    ) -> PaymentStream:
        stream = PaymentStream(
            id=new_id(),
            from_agent_id=from_agent_id,
            to_agent_id=to_agent_id,
            rate_lamports_per_second=sol_to_lamports(rate_sol_per_second),
            total_budget_lamports=sol_to_lamports(budget_sol),
            memo=memo,
            token=token,
        )
        _streams[stream.id] = stream
        self._start_stream(stream)
        logger.info(f"Stream created: {stream.id[:8]} rate={rate_sol_per_second} SOL/s budget={budget_sol} SOL")
        return stream

    def pause(self, stream_id: str) -> Optional[PaymentStream]:
        stream = _streams.get(stream_id)
        if stream and stream.status == StreamStatus.ACTIVE:
            stream.status = StreamStatus.PAUSED
        return stream

    def resume(self, stream_id: str) -> Optional[PaymentStream]:
        stream = _streams.get(stream_id)
        if stream and stream.status == StreamStatus.PAUSED:
            stream.status = StreamStatus.ACTIVE
            self._start_stream(stream)
        return stream

    def cancel(self, stream_id: str) -> Optional[PaymentStream]:
        stream = _streams.get(stream_id)
        if stream:
            stream.status = StreamStatus.CANCELLED
            stream.ended_at = utcnow_iso()
        return stream

    def get(self, stream_id: str) -> Optional[PaymentStream]:
        return _streams.get(stream_id)

    def list_all(self, agent_id: Optional[str] = None) -> list[PaymentStream]:
        if agent_id:
            return [s for s in _streams.values() if s.from_agent_id == agent_id or s.to_agent_id == agent_id]
        return list(_streams.values())

    def _start_stream(self, stream: PaymentStream) -> None:
        stream.started_at = utcnow_iso()
        tick = self._config.STREAM_TICK_SECONDS
        thread = threading.Thread(target=self._stream_loop, args=(stream, tick), daemon=True)
        self._threads[stream.id] = thread
        thread.start()

    def _stream_loop(self, stream: PaymentStream, tick: int) -> None:
        while stream.status == StreamStatus.ACTIVE and stream.remaining_lamports > 0:
            time.sleep(tick)
            if stream.status != StreamStatus.ACTIVE:
                break
            tick_lamports = int(stream.rate_lamports_per_second * tick)
            tick_lamports = min(tick_lamports, stream.remaining_lamports)
            if tick_lamports <= 0:
                break
            try:
                self._engine.transfer(
                    from_agent_id=stream.from_agent_id,
                    to_agent_id=stream.to_agent_id,
                    amount_sol=lamports_to_sol(tick_lamports),
                    memo=f"stream:{stream.id[:8]}",
                    token=stream.token,
                )
                stream.streamed_lamports += tick_lamports
            except Exception as e:
                logger.error(f"Stream tick failed for {stream.id[:8]}: {e}")
                stream.status = StreamStatus.CANCELLED
                break

        if stream.status == StreamStatus.ACTIVE:
            stream.status = StreamStatus.COMPLETED
            stream.ended_at = utcnow_iso()
            logger.info(f"Stream {stream.id[:8]} completed")
