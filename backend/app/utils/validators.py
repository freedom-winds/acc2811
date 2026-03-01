from __future__ import annotations

from datetime import date, datetime

from app.errors import APIError


def parse_date(value: str, field_name: str = "date") -> str:
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise APIError(f"{field_name} must be YYYY-MM-DD", 400)
    return parsed.isoformat()


def date_or_today(value: str | None) -> str:
    if not value:
        return date.today().isoformat()
    return parse_date(value)


def require_fields(payload: dict, fields: list[str]) -> None:
    missing = [name for name in fields if payload.get(name) in (None, "")]
    if missing:
        raise APIError(f"Missing required fields: {', '.join(missing)}", 400)


def parse_int(value, field_name: str, min_value: int | None = None) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        raise APIError(f"{field_name} must be an integer", 400)
    if min_value is not None and parsed < min_value:
        raise APIError(f"{field_name} must be >= {min_value}", 400)
    return parsed


def parse_page_size(page_raw, size_raw, default_page: int = 1, default_size: int = 20) -> tuple[int, int]:
    page = parse_int(page_raw or default_page, "page", 1)
    size = parse_int(size_raw or default_size, "size", 1)
    if size > 200:
        raise APIError("size must be <= 200", 400)
    return page, size
