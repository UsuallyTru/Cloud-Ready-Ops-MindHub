import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template
from flask_wtf.csrf import CSRFError, CSRFProtect

from app.routes.web import web
from app.security.headers import apply_security_headers

csrf = CSRFProtect()


def create_app(test_config=None):
    project_root = Path(__file__).resolve().parent.parent
    load_dotenv(project_root / ".env")
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "test-only-change-me"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        # This lab is served over HTTP until TLS is configured. Keep this
        # explicit so enabling production mode does not break CSRF sessions.
        SESSION_COOKIE_SECURE=os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true",
        WTF_CSRF_TIME_LIMIT=3600,
        MAX_CONTENT_LENGTH=16 * 1024,
        PROJECT_ROOT=project_root,
        DB_HOST=os.getenv("DB_HOST", "10.0.2.95"),
        DB_PORT=int(os.getenv("DB_PORT", "3306")),
        DB_NAME=os.getenv("DB_NAME", "cloudready_ops"),
        DB_USER=os.getenv("DB_USER", "cloudready_app"),
        DB_PASSWORD=os.getenv("DB_PASSWORD", ""),
        DB_CONNECT_TIMEOUT=int(os.getenv("DB_CONNECT_TIMEOUT", "3")),
        WAZUH_ENABLED=os.getenv("WAZUH_ENABLED", "false").lower() == "true",
        WAZUH_URL=os.getenv("WAZUH_URL", ""),
        WAZUH_USERNAME=os.getenv("WAZUH_USERNAME", ""),
        WAZUH_PASSWORD=os.getenv("WAZUH_PASSWORD", ""),
        WAZUH_VERIFY_TLS=os.getenv("WAZUH_VERIFY_TLS", "true").lower() == "true",
    )
    if test_config:
        app.config.update(test_config)
    if not app.testing and app.config["SECRET_KEY"] == "test-only-change-me":
        raise RuntimeError("SECRET_KEY must be set in the environment")
    csrf.init_app(app)
    app.register_blueprint(web)
    app.after_request(apply_security_headers)

    @app.errorhandler(CSRFError)
    def csrf_error(_error):
        return jsonify(error="Invalid or expired request token."), 400

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", message="Page not found"), 404

    @app.errorhandler(500)
    def server_error(_error):
        return render_template("error.html", message="The request could not be completed"), 500

    return app
