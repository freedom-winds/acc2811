from __future__ import annotations

from app.db import get_db
from app.errors import APIError


ALLOWED_ASSIGN_ROLES = {"admin", "user"}


def list_users() -> list[dict]:
    db = get_db()
    rows = db.execute(
        "SELECT id, username, role, pwd_changed FROM users ORDER BY id ASC"
    ).fetchall()
    return [
        {
            "id": row["id"],
            "username": row["username"],
            "role": row["role"],
            "pwd_changed": int(row["pwd_changed"]),
        }
        for row in rows
    ]


def update_user_role(user_id: int, role: str) -> dict:
    if role not in ALLOWED_ASSIGN_ROLES:
        raise APIError("role must be admin or user", 400)

    db = get_db()
    row = db.execute("SELECT id, username, role, pwd_changed FROM users WHERE id = ?", (user_id,)).fetchone()
    if row is None:
        raise APIError("User not found", 404)

    db.execute(
        "UPDATE users SET role = ?, updated_at = datetime('now') WHERE id = ?",
        (role, user_id),
    )
    db.commit()

    updated = db.execute("SELECT id, username, role, pwd_changed FROM users WHERE id = ?", (user_id,)).fetchone()
    return {
        "id": updated["id"],
        "username": updated["username"],
        "role": updated["role"],
        "pwd_changed": int(updated["pwd_changed"]),
    }
