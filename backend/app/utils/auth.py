from __future__ import annotations

from datetime import datetime, timedelta, timezone
import uuid

import jwt

from app.errors import APIError


def generate_jti() -> str:
    return uuid.uuid4().hex


def create_access_token(user_id: int, role: str, secret_key: str, algorithm: str, expires_minutes: int, jti: str) -> tuple[str, datetime]:
    exp = datetime.now(tz=timezone.utc) + timedelta(minutes=expires_minutes)
    payload = {
        "sub": str(user_id),
        "role": role,
        "jti": jti,
        "exp": exp,
    }
    token = jwt.encode(payload, secret_key, algorithm=algorithm)
    return token, exp


def decode_access_token(token: str, secret_key: str, algorithm: str) -> dict:
    try:
        payload = jwt.decode(token, secret_key, algorithms=[algorithm])
    except jwt.ExpiredSignatureError as exc:
        raise APIError("Token expired", 401) from exc
    except jwt.InvalidTokenError as exc:
        raise APIError("Invalid token", 401) from exc
    return payload
