from flask import Blueprint, jsonify, request

from app.services.payment_engine import PaymentEngine
from app.services.agent_wallet import AgentWalletManager
from app.services.escrow import EscrowManager
from app.utils.logger import get_logger

bp = Blueprint("payment", __name__)
logger = get_logger(__name__)

_wallets = AgentWalletManager()
_engine = PaymentEngine(wallet_manager=_wallets)
_escrow = EscrowManager(payment_engine=_engine)


@bp.post("/transfer")
def transfer():
    body = request.get_json(silent=True) or {}
    required = ["from_agent_id", "to_agent_id", "amount_sol"]
    for field in required:
        if field not in body:
            return jsonify({"error": f"Missing field: {field}"}), 400
    try:
        record = _engine.transfer(
            from_agent_id=body["from_agent_id"],
            to_agent_id=body["to_agent_id"],
            amount_sol=float(body["amount_sol"]),
            memo=body.get("memo", ""),
            token=body.get("token", "SOL"),
        )
        return jsonify(record.to_dict())
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Transfer error: {e}")
        return jsonify({"error": str(e)}), 500


@bp.post("/batch")
def batch():
    body = request.get_json(silent=True) or {}
    from_id = body.get("from_agent_id")
    recipients = body.get("recipients", [])
    if not from_id or not recipients:
        return jsonify({"error": "from_agent_id and recipients required"}), 400
    try:
        records = _engine.batch_transfer(from_id, recipients, memo=body.get("memo", ""))
        return jsonify({"payments": [r.to_dict() for r in records], "count": len(records)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@bp.get("/ledger")
def ledger():
    limit = min(int(request.args.get("limit", 50)), 200)
    agent_id = request.args.get("agent_id")
    records = _engine.get_ledger(limit=limit, agent_id=agent_id)
    return jsonify({"payments": [r.to_dict() for r in records], "total": len(records)})


@bp.get("/<payment_id>")
def get_payment(payment_id: str):
    record = _engine.get_payment(payment_id)
    if not record:
        return jsonify({"error": "Payment not found"}), 404
    return jsonify(record.to_dict())


@bp.post("/escrow")
def create_escrow():
    body = request.get_json(silent=True) or {}
    required = ["from_agent_id", "to_agent_id", "amount_sol", "condition"]
    for field in required:
        if field not in body:
            return jsonify({"error": f"Missing field: {field}"}), 400
    try:
        escrow = _escrow.create(
            from_agent_id=body["from_agent_id"],
            to_agent_id=body["to_agent_id"],
            amount_sol=float(body["amount_sol"]),
            condition=body["condition"],
            token=body.get("token", "SOL"),
            timeout_seconds=body.get("timeout_seconds"),
        )
        return jsonify(escrow.to_dict())
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@bp.post("/escrow/<escrow_id>/release")
def release_escrow(escrow_id: str):
    escrow = _escrow.release(escrow_id)
    if not escrow:
        return jsonify({"error": "Escrow not found"}), 404
    return jsonify(escrow.to_dict())


@bp.post("/escrow/<escrow_id>/refund")
def refund_escrow(escrow_id: str):
    escrow = _escrow.refund(escrow_id)
    if not escrow:
        return jsonify({"error": "Escrow not found"}), 404
    return jsonify(escrow.to_dict())


@bp.get("/escrows")
def list_escrows():
    agent_id = request.args.get("agent_id")
    escrows = _escrow.list_all(agent_id=agent_id)
    return jsonify({"escrows": [e.to_dict() for e in escrows]})
