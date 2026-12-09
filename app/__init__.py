from flask import Flask, jsonify

from .config import config_by_name
from .extensions import cache, db, limiter, migrate
from .middleware import load_current_user
from .services import ServiceError


def handle_service_error(error):
    return jsonify({"error": error.message}), error.status


def handle_rate_limit(error):
    # 429 Too Many Requests; Flask-Limiter adds the X-RateLimit-* and Retry-After headers.
    return jsonify({"error": f"too many requests: limit is {error.description}"}), 429


def create_app(config_name="development"):
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])
    if not app.config.get("JWT_SECRET"):
        raise RuntimeError(
            "JWT_SECRET is not set. Copy .env.example to .env and put a long random secret in it."
        )

    db.init_app(app)
    migrate.init_app(app, db)  # flask db init / migrate / upgrade / stamp
    cache.init_app(app)  # SimpleCache, settings from the config class
    limiter.init_app(app)  # memory storage, settings from the config class
    app.before_request(load_current_user)
    app.register_error_handler(ServiceError, handle_service_error)
    app.register_error_handler(429, handle_rate_limit)

    from .routes.auth import auth_bp
    from .routes.recipes import recipes_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(recipes_bp, url_prefix="/recipes")
    return app
