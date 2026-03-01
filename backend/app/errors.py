from __future__ import annotations

from dataclasses import dataclass
from http import HTTPStatus

from flask import current_app
from werkzeug.exceptions import HTTPException

from app.utils.response import error_response


@dataclass
class APIError(Exception):
    message: str
    status_code: int = 400
    code: int | None = None
    data: dict | None = None

    def __post_init__(self) -> None:
        if self.code is None:
            self.code = self.status_code


def register_error_handlers(app) -> None:
    @app.errorhandler(APIError)
    def handle_api_error(exc: APIError):
        return error_response(exc.message, exc.code or exc.status_code, exc.status_code, exc.data)

    @app.errorhandler(HTTPException)
    def handle_http_error(exc: HTTPException):
        status = exc.code or 500
        return error_response(exc.description, status, status)

    @app.errorhandler(Exception)
    def handle_unexpected_error(exc: Exception):
        current_app.logger.exception("Unhandled exception", exc_info=exc)
        return error_response(HTTPStatus.INTERNAL_SERVER_ERROR.phrase, 500, 500)
