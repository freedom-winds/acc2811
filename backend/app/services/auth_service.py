from __future__ import annotations

from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from app.db import get_db
from app.errors import APIError


def get_user_by_username(username: str):
    db = get_db()
    row = db.execute(
        "SELECT id, username, password_hash, role, pwd_changed FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    return row


def get_user_by_id(user_id: int):
    db = get_db()
    row = db.execute(
        "SELECT id, username, password_hash, role, pwd_changed FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    return row


def authenticate_user(username: str, password: str):
    user = get_user_by_username(username)
    if not user or not check_password_hash(user["password_hash"], password):
        raise APIError("Invalid username or password", 401)
    return user


def store_token(jti: str, user_id: int, expires_at: datetime) -> None:
    db = get_db()
    db.execute(
        "INSERT INTO auth_tokens (jti, user_id, expires_at, revoked) VALUES (?, ?, ?, 0)",
        (jti, user_id, expires_at.isoformat()),
    )
    db.commit()


def is_token_revoked(jti: str) -> bool:
    db = get_db()
    row = db.execute(
        "SELECT revoked FROM auth_tokens WHERE jti = ?",
        (jti,),
    ).fetchone()
    if row is None:
        return True
    return bool(row["revoked"])


def revoke_token(jti: str) -> None:
    db = get_db()
    db.execute("UPDATE auth_tokens SET revoked = 1 WHERE jti = ?", (jti,))
    db.commit()


def update_user_password(user_id: int, new_password: str) -> None:
    password_hash = generate_password_hash(new_password)
    db = get_db()
    db.execute(
        "UPDATE users SET password_hash = ?, pwd_changed = 1, updated_at = datetime('now') WHERE id = ?",
        (password_hash, user_id),
    )
    db.commit()


def to_user_public(user) -> dict:
    return {
        "id": user["id"],
        "username": user["username"],
        "role": user["role"],
        "pwd_changed": int(user["pwd_changed"]),
        "force_reset_pwd": int(user["pwd_changed"]) == 0,
    }
