from __future__ import annotations

import math


def paginate_items(items: list[dict], page: int, size: int) -> tuple[list[dict], int]:
    total = len(items)
    if total == 0:
        return [], 0

    total_pages = math.ceil(total / size)
    start = (page - 1) * size
    end = start + size
    return items[start:end], total_pages
