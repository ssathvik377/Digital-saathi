"""Main Flask application factory and entry point for Digital Saathi."""

import os
from datetime import timedelta

from flask import Flask, render_template, session

from database import DEFAULT_DB_PATH, get_db_connection, init_db
from i18n import SUPPORTED_LANGUAGES, get_speech_code, get_ui, normalize_language
from routes.admin import admin_bp
from routes.api import api_bp
from routes.auth import auth_bp
from routes.main import main_bp
from security import generate_csrf_token, require_csrf
from services import get_learner


def create_app(test_config=None):
    """Create and configure the Digital Saathi Flask application."""
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "digital-saathi-senior-friendly-key-2026"),
        DATABASE=os.environ.get("DIGITAL_SAATHI_DB", DEFAULT_DB_PATH),
        PERMANENT_SESSION_LIFETIME=timedelta(days=30),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )

    if test_config:
        app.config.update(test_config)

    init_db(app.config["DATABASE"])

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)

    @app.before_request
    def _csrf_guard():
        return require_csrf()

    @app.context_processor
    def inject_learner_and_i18n():
        conn = get_db_connection(app.config["DATABASE"])
        try:
            auth_user_id = session.get("auth_user_id")
            if auth_user_id:
                learner = get_learner(conn, auth_user_id)
                if learner.get("is_guest"):
                    # Guard against invalid/deleted authenticated ID falling back to guest
                    session.pop("auth_user_id", None)
                    auth_user_id = None
            if not auth_user_id:
                learner_id = session.get("learner_id", 1)
                learner = get_learner(conn, learner_id)
                if session.get("guest_language"):
                    learner["language"] = normalize_language(session["guest_language"])
                if session.get("guest_voice_language"):
                    learner["voice_language"] = normalize_language(session["guest_voice_language"])
            session["learner_id"] = learner["id"]
        finally:
            conn.close()

        ui = get_ui(learner["language"])
        return {
            "learner": learner,
            "is_authenticated": bool(session.get("auth_user_id")),
            "ui": ui,
            "languages": SUPPORTED_LANGUAGES,
            "voice_speech_code": get_speech_code(learner["voice_language"]),
            "ui_speech_code": get_speech_code(learner["language"]),
            "csrf_token": generate_csrf_token,
        }

    @app.errorhandler(404)
    def page_not_found(_error):
        return (
            render_template(
                "error.html",
                code=404,
                active_nav="home",
            ),
            404,
        )

    @app.errorhandler(403)
    def forbidden(_error):
        return (
            render_template(
                "error.html",
                code=403,
                active_nav="home",
            ),
            403,
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
