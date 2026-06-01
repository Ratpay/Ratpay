import sys, os
from unittest.mock import MagicMock
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.services.agent_wallet import AgentWalletManager, _registry
from app.services.payment_engine import PaymentEngine
from app.services.escrow import EscrowManager, EscrowStatus, _escrows
from app.services.solana_client import TransactionResult


def setup_function():
    _registry.clear()
    _escrows.clear()


def make_stack():
    mock_client = MagicMock()
    mock_client.simulate_transfer.return_value = TransactionResult(
        signature="sig_" + "x" * 84, success=True, slot=1
    )
    mock_client.get_balance.return_value = MagicMock(lamports=1_000_000_000, sol=1.0)
    wallets = AgentWalletManager(solana_client=mock_client)
    engine = PaymentEngine(wallet_manager=wallets, solana_client=mock_client)
    mgr = EscrowManager(payment_engine=engine)
    return wallets, engine, mgr


def test_escrow_create():
    wallets, _, mgr = make_stack()
    a = wallets.register("client")
    b = wallets.register("contractor")
    esc = mgr.create(a.id, b.id, 0.1, condition="deliver 500 words")
    assert esc.status == EscrowStatus.LOCKED
    assert esc.lamports == 100_000_000


def test_escrow_release():
    wallets, _, mgr = make_stack()
    a = wallets.register("buyer")
    b = wallets.register("seller")
    esc = mgr.create(a.id, b.id, 0.05, condition="task done")
    released = mgr.release(esc.id)
    assert released.status == EscrowStatus.RELEASED
    assert released.released_at is not None


def test_escrow_refund():
    wallets, _, mgr = make_stack()
    a = wallets.register("r_buyer")
    b = wallets.register("r_seller")
    esc = mgr.create(a.id, b.id, 0.05, condition="maybe done")
    refunded = mgr.refund(esc.id)
    assert refunded.status == EscrowStatus.REFUNDED


def test_escrow_not_found():
    _, _, mgr = make_stack()
    result = mgr.release("nonexistent-id")
    assert result is None


def test_list_escrows_by_agent():
    wallets, _, mgr = make_stack()
    a = wallets.register("list_a")
    b = wallets.register("list_b")
    mgr.create(a.id, b.id, 0.01, condition="x")
    mgr.create(a.id, b.id, 0.02, condition="y")
    all_esc = mgr.list_all(agent_id=a.id)
    assert len(all_esc) == 2
