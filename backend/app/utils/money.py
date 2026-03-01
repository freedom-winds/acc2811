from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from app.errors import APIError


TWOPLACES = Decimal("0.01")


def money_to_cents(value: str | int | float | Decimal, field_name: str = "amount") -> int:
    try:
        amount = Decimal(str(value)).quantize(TWOPLACES, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        raise APIError(f"Invalid money value for {field_name}", 400)

    if amount < 0:
        raise APIError(f"{field_name} must be >= 0", 400)

    return int(amount * 100)


def cents_to_money(cents: int) -> float:
    return float((Decimal(cents) / Decimal(100)).quantize(TWOPLACES, rounding=ROUND_HALF_UP))
