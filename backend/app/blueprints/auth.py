from __future__ import annotations

from werkzeug.security import check_password_hash

from flask import Blueprint, current_app, g, request

from app.errors import APIError
from app.middleware import login_required
from app.services import auth_service
from app.utils.auth import create_access_token, generate_jti
from app.utils.response import success_response
from app.utils.validators import require_fields

bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")


@bp.post("/login")
def login():
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["username", "password"])

    user = auth_service.authenticate_user(payload["username"], payload["password"])

    jti = generate_jti()
    token, exp = create_access_token(
        user_id=user["id"],
        role=user["role"],
        secret_key=current_app.config["SECRET_KEY"],
        algorithm=current_app.config["JWT_ALGORITHM"],
        expires_minutes=current_app.config["JWT_EXPIRES_MINUTES"],
        jti=jti,
    )
    auth_service.store_token(jti, user["id"], exp)

    data = {
        "user": auth_service.to_user_public(user),
        "token": token,
    }
    response, status = success_response(data)
    response.set_cookie(
        "access_token",
        token,
        max_age=current_app.config["JWT_EXPIRES_MINUTES"] * 60,
        httponly=True,
        samesite="Lax",
    )
    return response, status


@bp.get("/me")
@login_required
def me():
    return success_response(auth_service.to_user_public(g.current_user))


@bp.post("/change-password")
@login_required
def change_password():
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["old_password", "new_password"])

    old_password = payload["old_password"]
    new_password = payload["new_password"]

    if len(new_password) < 8:
        raise APIError("new_password must be at least 8 characters", 400)
    if new_password == old_password:
        raise APIError("new_password must be different from old_password", 400)

    if not check_password_hash(g.current_user["password_hash"], old_password):
        raise APIError("old_password is incorrect", 400)

    auth_service.update_user_password(g.current_user["id"], new_password)
    updated_user = auth_service.get_user_by_id(g.current_user["id"])
    return success_response(auth_service.to_user_public(updated_user), "password updated")


@bp.post("/logout")
@login_required
def logout():
    jti = getattr(g, "current_token_jti", None)
    if jti:
        auth_service.revoke_token(jti)

    response, status = success_response({}, "logged out")
    response.delete_cookie("access_token")
    return response, status
