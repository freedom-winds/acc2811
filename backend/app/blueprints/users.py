from __future__ import annotations

from flask import Blueprint, request

from app.middleware import super_required
from app.services import user_service
from app.utils.response import success_response
from app.utils.validators import require_fields

bp = Blueprint("users", __name__, url_prefix="/api/v1/users")


@bp.get("")
@super_required
def list_users():
    return success_response(user_service.list_users())


@bp.put("/<int:user_id>/role")
@super_required
def update_role(user_id: int):
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["role"])
    result = user_service.update_user_role(user_id, payload["role"])
    return success_response(result, "role updated")
