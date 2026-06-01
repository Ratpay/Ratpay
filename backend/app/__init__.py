import logging
import warnings

warnings.filterwarnings("ignore", category=DeprecationWarning)

from flask import Flask, jsonify
from flask_cors import CORS

from app.config import Config
from app.utils.logger import get_logger

logger = get_logger(__name__)


def create_app(config_class: type = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.json.ensure_ascii = False

    CORS(app, resources={r"/api/*": {"origins": "*"}})
    logging.getLogger("werkzeug").setLevel(logging.WARNING)

    from app.api.payment import bp as payment_bp
    from app.api.agent import bp as agent_bp
    from app.api.stream import bp as stream_bp

    app.register_blueprint(payment_bp, url_prefix="/api/payment")
    app.register_blueprint(agent_bp, url_prefix="/api/agent")
    app.register_blueprint(stream_bp, url_prefix="/api/stream")

    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "service": "ratpay"})

    @app.before_request
    def log_request():
        from flask import request
        logger.debug(f"→ {request.method} {request.path}")

    logger.info("Ratpay backend initialized")
    return app
