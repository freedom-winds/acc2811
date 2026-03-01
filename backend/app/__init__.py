from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, send_from_directory
from flask_cors import CORS

from app.blueprints.auth import bp as auth_bp
from app.blueprints.export import bp as export_bp
from app.blueprints.funds import bp as funds_bp
from app.blueprints.users import bp as users_bp
from app.config import Config
from app.db import init_app as init_db_app
from app.errors import register_error_handlers
from app.logging_conf import configure_logging
from app.middleware import init_auth_middleware
from app.utils.response import success_response


def create_app(test_config: dict | None = None) -> Flask:
    load_dotenv()
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    app.config["DATABASE_PATH"] = Path(app.config["DATABASE_PATH"])
    app.config["UPLOAD_FOLDER"] = Path(app.config["UPLOAD_FOLDER"])
    app.config["LOG_FILE"] = Path(app.config["LOG_FILE"])

    app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)
    app.config["LOG_FILE"].parent.mkdir(parents=True, exist_ok=True)
    app.config["DATABASE_PATH"].parent.mkdir(parents=True, exist_ok=True)

    configure_logging(app.config["LOG_FILE"])
    CORS(app, supports_credentials=True)

    init_db_app(app)
    init_auth_middleware(app)
    register_error_handlers(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(funds_bp)
    app.register_blueprint(export_bp)

    @app.get("/health")
    def health_check():
        return success_response({"status": "ok"})

    @app.get("/uploads/<path:filename>")
    def get_upload(filename: str):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    return app
