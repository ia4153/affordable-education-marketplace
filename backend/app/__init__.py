import os
from flask import Flask, jsonify
from flask_cors import CORS

from .config import Config, config_by_name
from .extensions import db, login_manager, migrate


def create_app(config_name: str | None = None) -> Flask:
    """Application factory for the Affordable Education Marketplace backend."""
    app = Flask(__name__)

    environment = config_name or os.getenv("FLASK_ENV", "development")
    app.config.from_object(config_by_name.get(environment, Config))

    # Enable CORS for local static files (null origin) and local dev servers
    CORS(
        app,
        supports_credentials=True,
        resources={
            r"/api/*": {"origins": ["*", "null"]},
            r"/auth/*": {"origins": ["*", "null"]},
            r"/health": {"origins": ["*", "null"]},
        },
    )

    register_extensions(app)
    register_blueprints(app)
    register_error_handlers(app)
    with app.app_context():
        from . import models  # noqa: F401

    return app


def register_extensions(app: Flask) -> None:
    """Bind Flask extensions to the application."""
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.session_protection = "strong"

    @login_manager.unauthorized_handler
    def handle_unauthorized():
        return jsonify({"error": "Authentication required"}), 401


def register_blueprints(app: Flask) -> None:
    """Register blueprints with the application."""
    from .routes.auth import auth_bp
    from .routes.base import base_bp
    from .routes.marketplace import market_bp

    app.register_blueprint(base_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(market_bp)


def register_error_handlers(app: Flask) -> None:
    """Provide consistent JSON error responses."""

    @app.errorhandler(404)
    def handle_404(_: Exception):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(500)
    def handle_500(_: Exception):
        return jsonify({"error": "Internal server error"}), 500


