from __future__ import annotations

from pathlib import Path

import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from app.db import get_db, init_db


DEFAULT_PASSWORD = "Password123!"


@pytest.fixture()
def app(tmp_path: Path):
    database = tmp_path / "test.db"
    uploads = tmp_path / "uploads"
    log_file = tmp_path / "test.log"

    app = create_app(
        {
            "TESTING": True,
            "DATABASE_PATH": database,
            "UPLOAD_FOLDER": uploads,
            "LOG_FILE": log_file,
            "SECRET_KEY": "test-secret",
            "JWT_EXPIRES_MINUTES": 60,
        }
    )

    with app.app_context():
        init_db()
        db = get_db()
        db.executemany(
            """
            INSERT INTO users (username, password_hash, role, pwd_changed)
            VALUES (?, ?, ?, ?)
            """,
            [
                ("super1", generate_password_hash(DEFAULT_PASSWORD), "super", 1),
                ("admin1", generate_password_hash(DEFAULT_PASSWORD), "admin", 1),
                ("user1", generate_password_hash(DEFAULT_PASSWORD), "user", 1),
                ("needreset", generate_password_hash(DEFAULT_PASSWORD), "user", 0),
            ],
        )
        db.commit()

    yield app


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def login_as(client):
    def _login(username: str, password: str = DEFAULT_PASSWORD) -> dict:
        resp = client.post(
            "/api/v1/auth/login",
            json={"username": username, "password": password},
        )
        data = resp.get_json()
        token = data["data"]["token"]
        return {"Authorization": f"Bearer {token}"}

    return _login
