from __future__ import annotations

from flask import jsonify


def success_response(data: dict | list | None = None, msg: str = "success", code: int = 200, http_status: int = 200):
    return jsonify({"code": code, "msg": msg, "data": data if data is not None else {}}), http_status


def error_response(msg: str, code: int, http_status: int, data: dict | None = None):
    return jsonify({"code": code, "msg": msg, "data": data if data is not None else {}}), http_status
