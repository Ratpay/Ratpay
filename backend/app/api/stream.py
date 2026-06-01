from flask import Blueprint, jsonify, request

from app.services.stream_payment import StreamManager
from app.utils.logger import get_logger

bp = Blueprint("stream", __name__)
logger = get_logger(__name__)

_streams = StreamManager()


@bp.post("/create")
def create_stream():
    body = request.get_json(silent=True) or {}
    required = ["from_agent_id", "to_agent_id", "rate_sol_per_second", "budget_sol"]
    for field in required:
        if field not in body:
            return jsonify({"error": f"Missing field: {field}"}), 400
    try:
        stream = _streams.create(
            from_agent_id=body["from_agent_id"],
            to_agent_id=body["to_agent_id"],
            rate_sol_per_second=float(body["rate_sol_per_second"]),
            budget_sol=float(body["budget_sol"]),
            memo=body.get("memo", ""),
            token=body.get("token", "SOL"),
        )
        return jsonify(stream.to_dict()), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@bp.get("/")
def list_streams():
    agent_id = request.args.get("agent_id")
    streams = _streams.list_all(agent_id=agent_id)
    return jsonify({"streams": [s.to_dict() for s in streams], "total": len(streams)})


@bp.get("/<stream_id>")
def get_stream(stream_id: str):
    stream = _streams.get(stream_id)
    if not stream:
        return jsonify({"error": "Stream not found"}), 404
    return jsonify(stream.to_dict())


@bp.post("/<stream_id>/pause")
def pause_stream(stream_id: str):
    stream = _streams.pause(stream_id)
    if not stream:
        return jsonify({"error": "Stream not found"}), 404
    return jsonify(stream.to_dict())


@bp.post("/<stream_id>/resume")
def resume_stream(stream_id: str):
    stream = _streams.resume(stream_id)
    if not stream:
        return jsonify({"error": "Stream not found"}), 404
    return jsonify(stream.to_dict())


@bp.post("/<stream_id>/cancel")
def cancel_stream(stream_id: str):
    stream = _streams.cancel(stream_id)
    if not stream:
        return jsonify({"error": "Stream not found"}), 404
    return jsonify(stream.to_dict())
