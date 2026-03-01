from __future__ import annotations

from functools import wraps

from flask import current_app, g, request

from app.errors import APIError
from app.services import auth_service
from app.utils.auth import decode_access_token


FORCE_PASSWORD_ALLOWED_PATHS = {
    "/api/v1/auth/login",
    "/api/v1/auth/me",
    "/api/v1/auth/logout",
    "/api/v1/auth/change-password",
}


def _extract_token() -> str | None:
    header = request.headers.get("Authorization", "")
    if header.startswith("Bearer "):
        return header[7:].strip()

    cookie_token = request.cookies.get("access_token")
    if cookie_token:
        return cookie_token
    return None


def _load_current_user() -> None:
    g.current_user = None
    g.current_token_jti = None

    token = _extract_token()
    if not token:
        return

    payload = decode_access_token(
        token,
        current_app.config["SECRET_KEY"],
        current_app.config["JWT_ALGORITHM"],
    )

    user_id = int(payload.get("sub"))
    jti = payload.get("jti")
    if not jti:
        raise APIError("Invalid token", 401)

    if auth_service.is_token_revoked(jti):
        raise APIError("Token revoked", 401)

    user = auth_service.get_user_by_id(user_id)
    if user is None:
        raise APIError("User not found", 401)

    g.current_user = user
    g.current_token_jti = jti


def _enforce_pwd_change() -> None:
    if not request.path.startswith("/api/v1"):
        return

    user = getattr(g, "current_user", None)
    if user is None:
        return

    if int(user["pwd_changed"]) == 1:
        return

    if request.path in FORCE_PASSWORD_ALLOWED_PATHS:
        return

    raise APIError("Password reset required", 403, data={"force_reset_pwd": True})


def init_auth_middleware(app) -> None:
    @app.before_request
    def before_request_load_user():
        try:
            _load_current_user()
        except APIError:
            if request.path == "/api/v1/auth/login":
                g.current_user = None
                g.current_token_jti = None
                return None
            raise

    @app.before_request
    def before_request_force_pwd_change():
        _enforce_pwd_change()


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if getattr(g, "current_user", None) is None:
            raise APIError("Unauthorized", 401)
        return func(*args, **kwargs)

    return wrapper


def roles_required(*allowed_roles: str):
    allowed = set(allowed_roles)

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            user = getattr(g, "current_user", None)
            if user is None:
                raise APIError("Unauthorized", 401)
            if user["role"] not in allowed:
                raise APIError("Forbidden", 403)
            return func(*args, **kwargs)

        return wrapper

    return decorator


def super_required(func):
    return roles_required("super")(func)


def admin_or_super_required(func):
    return roles_required("admin", "super")(func)
