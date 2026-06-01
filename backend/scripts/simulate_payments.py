#!/usr/bin/env python3
"""
Simulate a multi-agent payment workflow for Ratpay.

Registers 4 agents, runs transfers, streams, and escrow operations.

Usage:
    python scripts/simulate_payments.py
"""
import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.config import Config
from app.services.agent_wallet import AgentWalletManager
from app.services.payment_engine import PaymentEngine
from app.services.stream_payment import StreamManager
from app.services.escrow import EscrowManager
from app.utils.logger import get_logger
from app.utils.helpers import format_sol

logger = get_logger("simulate")

AGENTS = [
    {"name": "orchestrator", "description": "Top-level task coordinator", "tags": ["coordinator"]},
    {"name": "researcher",   "description": "Web research and data gathering", "tags": ["worker"]},
    {"name": "writer",       "description": "Content generation agent", "tags": ["worker"]},
    {"name": "validator",    "description": "Output validation and QA", "tags": ["worker"]},
]


def main():
    print("\n🐀 Ratpay Payment Simulation\n" + "="*50)

    wallets = AgentWalletManager()
    engine = PaymentEngine(wallet_manager=wallets)
    streams = StreamManager(payment_engine=engine)
    escrow_mgr = EscrowManager(payment_engine=engine)

    # Register agents
    registered = {}
    for a in AGENTS:
        w = wallets.register(a["name"], a["description"], a["tags"])
        registered[a["name"]] = w
        print(f"  ✓ Registered [{w.name}] pubkey={w.pubkey[:12]}...")

    print()

    # 1. Simple transfer: orchestrator → researcher
    print("1. Transfer: orchestrator → researcher (0.05 SOL)")
    rec = engine.transfer(
        from_agent_id=registered["orchestrator"].id,
        to_agent_id=registered["researcher"].id,
        amount_sol=0.05,
        memo="research task payment",
    )
    print(f"   {rec.status.value.upper()} | sig={rec.signature[:16]}...")

    # 2. Batch payment: orchestrator → writer + validator
    print("\n2. Batch: orchestrator → writer + validator")
    batch_recs = engine.batch_transfer(
        from_agent_id=registered["orchestrator"].id,
        recipients=[
            {"agent_id": registered["writer"].id, "amount_sol": 0.03},
            {"agent_id": registered["validator"].id, "amount_sol": 0.01},
        ],
        memo="task completion split",
    )
    for r in batch_recs:
        print(f"   → {r.to_agent_id[:8]}... {r.status.value.upper()}")

    # 3. Escrow: orchestrator locks funds for writer until task complete
    print("\n3. Escrow: lock 0.1 SOL until writer delivers draft")
    esc = escrow_mgr.create(
        from_agent_id=registered["orchestrator"].id,
        to_agent_id=registered["writer"].id,
        amount_sol=0.1,
        condition="writer delivers 1000-word draft approved by validator",
    )
    print(f"   Created: {esc.id[:8]} | status={esc.status.value}")
    print(f"   Releasing escrow...")
    esc = escrow_mgr.release(esc.id)
    print(f"   Released: status={esc.status.value} sig={esc.release_signature[:16] if esc.release_signature else 'n/a'}...")

    # 4. Stream: researcher → orchestrator at 0.0001 SOL/s for 3 ticks
    print("\n4. Stream: researcher → orchestrator @ 0.0001 SOL/s (budget=0.001 SOL)")
    stream = streams.create(
        from_agent_id=registered["researcher"].id,
        to_agent_id=registered["orchestrator"].id,
        rate_sol_per_second=0.0001,
        budget_sol=0.001,
        memo="live data feed payment",
    )
    print(f"   Stream {stream.id[:8]} started | status={stream.status.value}")
    time.sleep(0.5)
    s = streams.get(stream.id)
    print(f"   Streamed: {s.streamed_lamports} lamports | {s.completion_pct:.1f}% complete")

    # Ledger summary
    print("\n" + "="*50)
    ledger = engine.get_ledger(limit=20)
    print(f"Total payments in ledger: {len(ledger)}")
    for r in ledger[:5]:
        print(f"  [{r.status.value}] {r.payment_type.value} {format_sol(r.lamports)} {r.from_agent_id[:6]}→{r.to_agent_id[:6]}")

    print("\n✓ Simulation complete\n")


if __name__ == "__main__":
    main()
