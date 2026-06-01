import sys, os
from unittest.mock import MagicMock, patch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.services.agent_wallet import AgentWalletManager, _registry
from app.services.payment_engine import PaymentEngine, PaymentStatus, PaymentType
from app.services.solana_client import TransactionResult


def setup_function():
    _registry.clear()


def make_engine():
    mock_client = MagicMock()
    mock_client.simulate_transfer.return_value = TransactionResult(
        signature="abc123" * 10, success=True, slot=300_000_000
    )
    mock_client.get_balance.return_value = MagicMock(lamports=1_000_000_000, sol=1.0)
    wallets = AgentWalletManager(solana_client=mock_client)
    engine = PaymentEngine(wallet_manager=wallets, solana_client=mock_client)
    return engine, wallets


def test_transfer_confirmed():
    engine, wallets = make_engine()
    a = wallets.register("agent_a")
    b = wallets.register("agent_b")
    rec = engine.transfer(a.id, b.id, amount_sol=0.05, memo="test")
    assert rec.status == PaymentStatus.CONFIRMED
    assert rec.signature is not None
    assert rec.lamports == 50_000_000


def test_transfer_updates_stats():
    engine, wallets = make_engine()
    a = wallets.register("payer")
    b = wallets.register("payee")
    engine.transfer(a.id, b.id, amount_sol=0.1)
    assert wallets.get(a.id).total_sent_lamports == 100_000_000
    assert wallets.get(b.id).total_received_lamports == 100_000_000
    assert wallets.get(a.id).tx_count == 1


def test_transfer_invalid_from():
    engine, wallets = make_engine()
    b = wallets.register("payee")
    try:
        engine.transfer("nonexistent", b.id, 0.01)
        assert False, "Should have raised"
    except ValueError as e:
        assert "not found" in str(e).lower()


def test_transfer_exceeds_max():
    engine, wallets = make_engine()
    a = wallets.register("rich_agent")
    b = wallets.register("poor_agent")
    try:
        engine.transfer(a.id, b.id, amount_sol=999.0)
        assert False
    except ValueError:
        pass


def test_batch_transfer():
    engine, wallets = make_engine()
    payer = wallets.register("orchestrator")
    w1 = wallets.register("worker1")
    w2 = wallets.register("worker2")
    records = engine.batch_transfer(
        payer.id,
        [{"agent_id": w1.id, "amount_sol": 0.01}, {"agent_id": w2.id, "amount_sol": 0.02}],
    )
    assert len(records) == 2
    assert all(r.status == PaymentStatus.CONFIRMED for r in records)


def test_ledger_stores_payments():
    engine, wallets = make_engine()
    a = wallets.register("a")
    b = wallets.register("b")
    engine.transfer(a.id, b.id, 0.001)
    engine.transfer(a.id, b.id, 0.002)
    ledger = engine.get_ledger(limit=10)
    assert len(ledger) >= 2


def test_get_payment_by_id():
    engine, wallets = make_engine()
    a = wallets.register("a2")
    b = wallets.register("b2")
    rec = engine.transfer(a.id, b.id, 0.005)
    found = engine.get_payment(rec.id)
    assert found is not None
    assert found.id == rec.id
