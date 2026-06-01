from flask import Blueprint, jsonify, request

from app.services.agent_wallet import AgentWalletManager
from app.services.llm_router import LLMRouter
from app.utils.logger import get_logger

bp = Blueprint("agent", __name__)
logger = get_logger(__name__)

_wallets = AgentWalletManager()
_router = LLMRouter()


@bp.post("/register")
def register():
    body = request.get_json(silent=True) or {}
    name = body.get("name", "").strip()
    if not name:
        return jsonify({"error": "name is required"}), 400
    try:
        wallet = _wallets.register(
            name=name,
            description=body.get("description", ""),
            tags=body.get("tags", []),
        )
        return jsonify(wallet.to_dict()), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@bp.get("/")
def list_agents():
    agents = _wallets.list_all()
    return jsonify({"agents": [a.to_dict() for a in agents], "total": len(agents)})


@bp.get("/<agent_id>")
def get_agent(agent_id: str):
    wallet = _wallets.get(agent_id)
    if not wallet:
        return jsonify({"error": "Agent not found"}), 404
    return jsonify(wallet.to_dict())


@bp.get("/<agent_id>/balance")
def get_balance(agent_id: str):
    balance = _wallets.get_balance(agent_id)
    if not balance:
        return jsonify({"error": "Agent not found"}), 404
    return jsonify(balance)


@bp.post("/route")
def route_payment():
    body = request.get_json(silent=True) or {}
    intent = body.get("intent", "").strip()
    if not intent:
        return jsonify({"error": "intent is required"}), 400
    try:
        result = _router.route(intent=intent, context=body.get("context"))
        return jsonify({
            "action": result.action,
            "from_agent": result.from_agent,
            "to_agent": result.to_agent,
            "amount_sol": result.amount_sol,
            "token": result.token,
            "memo": result.memo,
            "confidence": result.confidence,
            "reason": result.reason,
        })
    except Exception as e:
        logger.error(f"Route error: {e}")
        return jsonify({"error": str(e)}), 500
