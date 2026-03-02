from __future__ import annotations

from pathlib import Path

from app.db import get_db
from app.errors import APIError
from app.utils.files import delete_file_if_exists
from app.utils.money import cents_to_money
from app.utils.pagination import paginate_items


def create_income(date_value: str, amount_cents: int, income_type: str, created_by: int) -> dict:
    if income_type not in {"online", "offline"}:
        raise APIError("income_type must be online or offline", 400)

    db = get_db()
    cur = db.execute(
        """
        INSERT INTO income_records (date, amount_cents, income_type, created_by)
        VALUES (?, ?, ?, ?)
        """,
        (date_value, amount_cents, income_type, created_by),
    )
    db.commit()
    return get_income(cur.lastrowid)


def update_income(record_id: int, date_value: str, amount_cents: int, income_type: str) -> dict:
    if income_type not in {"online", "offline"}:
        raise APIError("income_type must be online or offline", 400)

    db = get_db()
    exists = db.execute("SELECT id FROM income_records WHERE id = ?", (record_id,)).fetchone()
    if exists is None:
        raise APIError("Income record not found", 404)

    db.execute(
        """
        UPDATE income_records
        SET date = ?, amount_cents = ?, income_type = ?, updated_at = datetime('now')
        WHERE id = ?
        """,
        (date_value, amount_cents, income_type, record_id),
    )
    db.commit()
    return get_income(record_id)


def get_income(record_id: int) -> dict:
    db = get_db()
    row = db.execute(
        "SELECT id, date, amount_cents, income_type FROM income_records WHERE id = ?",
        (record_id,),
    ).fetchone()
    if row is None:
        raise APIError("Income record not found", 404)
    return {
        "id": row["id"],
        "date": row["date"],
        "amount": cents_to_money(row["amount_cents"]),
        "income_type": row["income_type"],
    }


def create_collect(
    date_value: str,
    attendees: int,
    per_capita_cents: int,
    online_amount_cents: int,
    offline_amount_cents: int,
    created_by: int,
) -> dict:
    total = attendees * per_capita_cents
    if online_amount_cents + offline_amount_cents != total:
        raise APIError("online_amount + offline_amount must equal attendees * per_capita", 400)

    db = get_db()
    cur = db.execute(
        """
        INSERT INTO collect_records
        (date, attendees, per_capita_cents, online_amount_cents, offline_amount_cents, created_by)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (date_value, attendees, per_capita_cents, online_amount_cents, offline_amount_cents, created_by),
    )
    db.commit()
    return get_collect(cur.lastrowid)


def update_collect(
    record_id: int,
    date_value: str,
    attendees: int,
    per_capita_cents: int,
    online_amount_cents: int,
    offline_amount_cents: int,
) -> dict:
    total = attendees * per_capita_cents
    if online_amount_cents + offline_amount_cents != total:
        raise APIError("online_amount + offline_amount must equal attendees * per_capita", 400)

    db = get_db()
    exists = db.execute("SELECT id FROM collect_records WHERE id = ?", (record_id,)).fetchone()
    if exists is None:
        raise APIError("Collect record not found", 404)

    db.execute(
        """
        UPDATE collect_records
        SET date = ?, attendees = ?, per_capita_cents = ?, online_amount_cents = ?, offline_amount_cents = ?,
            updated_at = datetime('now')
        WHERE id = ?
        """,
        (date_value, attendees, per_capita_cents, online_amount_cents, offline_amount_cents, record_id),
    )
    db.commit()
    return get_collect(record_id)


def get_collect(record_id: int) -> dict:
    db = get_db()
    row = db.execute(
        """
        SELECT id, date, attendees, per_capita_cents, online_amount_cents, offline_amount_cents
        FROM collect_records WHERE id = ?
        """,
        (record_id,),
    ).fetchone()
    if row is None:
        raise APIError("Collect record not found", 404)
    return {
        "id": row["id"],
        "date": row["date"],
        "attendees": row["attendees"],
        "per_capita": cents_to_money(row["per_capita_cents"]),
        "online_amount": cents_to_money(row["online_amount_cents"]),
        "offline_amount": cents_to_money(row["offline_amount_cents"]),
        "amount": cents_to_money(row["online_amount_cents"] + row["offline_amount_cents"]),
    }


def create_expense(
    date_value: str,
    payer: str,
    content: str,
    remark: str,
    amount_cents: int,
    status: int,
    created_by: int,
    proof_filenames: list[str],
) -> dict:
    if status not in {0, 1, 2}:
        raise APIError("status must be 0, 1, or 2", 400)
    if not 1 <= len(proof_filenames) <= 9:
        raise APIError("proofs must contain between 1 and 9 images", 400)

    db = get_db()
    cur = db.execute(
        """
        INSERT INTO expense_records (date, payer, content, remark, amount_cents, status, created_by)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (date_value, payer, content, remark, amount_cents, status, created_by),
    )
    expense_id = cur.lastrowid

    for idx, filename in enumerate(proof_filenames):
        db.execute(
            "INSERT INTO expense_proofs (expense_id, file_path, sort_order) VALUES (?, ?, ?)",
            (expense_id, filename, idx),
        )

    db.commit()
    return get_expense(expense_id)


def update_expense(
    expense_id: int,
    *,
    date_value: str,
    payer: str,
    content: str,
    remark: str,
    amount_cents: int,
    final_proofs: list[str],
) -> dict:
    if not 1 <= len(final_proofs) <= 9:
        raise APIError("proofs must contain between 1 and 9 images", 400)

    db = get_db()
    exists = db.execute("SELECT id FROM expense_records WHERE id = ?", (expense_id,)).fetchone()
    if exists is None:
        raise APIError("Expense record not found", 404)

    db.execute(
        """
        UPDATE expense_records
        SET date = ?, payer = ?, content = ?, remark = ?, amount_cents = ?, updated_at = datetime('now')
        WHERE id = ?
        """,
        (date_value, payer, content, remark, amount_cents, expense_id),
    )
    db.execute("DELETE FROM expense_proofs WHERE expense_id = ?", (expense_id,))

    for idx, filename in enumerate(final_proofs):
        db.execute(
            "INSERT INTO expense_proofs (expense_id, file_path, sort_order) VALUES (?, ?, ?)",
            (expense_id, filename, idx),
        )

    db.commit()
    return get_expense(expense_id)


def set_expense_status(expense_id: int, status: int) -> dict:
    if status not in {0, 1, 2}:
        raise APIError("status must be 0, 1, or 2", 400)

    db = get_db()
    cur = db.execute(
        "UPDATE expense_records SET status = ?, updated_at = datetime('now') WHERE id = ?",
        (status, expense_id),
    )
    if cur.rowcount == 0:
        raise APIError("Expense record not found", 404)
    db.commit()
    return get_expense(expense_id)


def get_expense(expense_id: int) -> dict:
    db = get_db()
    row = db.execute(
        "SELECT id, date, payer, content, remark, amount_cents, status FROM expense_records WHERE id = ?",
        (expense_id,),
    ).fetchone()
    if row is None:
        raise APIError("Expense record not found", 404)

    proofs = db.execute(
        "SELECT file_path FROM expense_proofs WHERE expense_id = ? ORDER BY sort_order ASC, id ASC",
        (expense_id,),
    ).fetchall()

    return {
        "id": row["id"],
        "date": row["date"],
        "payer": row["payer"],
        "content": row["content"],
        "remark": row["remark"] or "",
        "amount": cents_to_money(row["amount_cents"]),
        "status": row["status"],
        "proofs": [proof["file_path"] for proof in proofs],
    }


def get_expense_proofs(expense_id: int) -> list[str]:
    db = get_db()
    rows = db.execute(
        "SELECT file_path FROM expense_proofs WHERE expense_id = ? ORDER BY sort_order ASC, id ASC",
        (expense_id,),
    ).fetchall()
    return [row["file_path"] for row in rows]


def get_total_balance_cents() -> int:
    db = get_db()
    collect_sum = db.execute(
        "SELECT COALESCE(SUM(online_amount_cents + offline_amount_cents), 0) AS v FROM collect_records"
    ).fetchone()["v"]
    income_sum = db.execute(
        "SELECT COALESCE(SUM(amount_cents), 0) AS v FROM income_records"
    ).fetchone()["v"]
    expense_sum = db.execute(
        "SELECT COALESCE(SUM(amount_cents), 0) AS v FROM expense_records WHERE status = 1"
    ).fetchone()["v"]
    return int(collect_sum + income_sum - expense_sum)


def _build_records(*, include_rejected: bool) -> list[dict]:
    db = get_db()

    collect_rows = db.execute(
        "SELECT id, date, attendees, per_capita_cents, online_amount_cents, offline_amount_cents FROM collect_records"
    ).fetchall()
    income_rows = db.execute(
        "SELECT id, date, amount_cents, income_type FROM income_records"
    ).fetchall()
    if include_rejected:
        expense_rows = db.execute(
            "SELECT id, date, payer, content, remark, amount_cents, status FROM expense_records"
        ).fetchall()
    else:
        expense_rows = db.execute(
            "SELECT id, date, payer, content, remark, amount_cents, status FROM expense_records WHERE status != 2"
        ).fetchall()

    proofs_map: dict[int, list[str]] = {}
    if expense_rows:
        ids = ",".join(str(r["id"]) for r in expense_rows)
        proof_rows = db.execute(
            f"SELECT expense_id, file_path FROM expense_proofs WHERE expense_id IN ({ids}) ORDER BY sort_order ASC, id ASC"
        ).fetchall()
        for row in proof_rows:
            proofs_map.setdefault(row["expense_id"], []).append(row["file_path"])

    data: list[dict] = []
    for row in collect_rows:
        amount_cents = row["online_amount_cents"] + row["offline_amount_cents"]
        data.append(
            {
                "id": row["id"],
                "type": "collect",
                "status": None,
                "amount": cents_to_money(amount_cents),
                "date": row["date"],
                "summary": "class fee collect",
                "attendees": row["attendees"],
                "per_capita": cents_to_money(row["per_capita_cents"]),
                "online_amount": cents_to_money(row["online_amount_cents"]),
                "offline_amount": cents_to_money(row["offline_amount_cents"]),
            }
        )

    for row in income_rows:
        data.append(
            {
                "id": row["id"],
                "type": "income",
                "status": None,
                "amount": cents_to_money(row["amount_cents"]),
                "date": row["date"],
                "summary": f"income ({row['income_type']})",
                "income_type": row["income_type"],
            }
        )

    for row in expense_rows:
        data.append(
            {
                "id": row["id"],
                "type": "expense",
                "status": row["status"],
                "amount": cents_to_money(row["amount_cents"]),
                "date": row["date"],
                "summary": row["content"],
                "content": row["content"],
                "payer": row["payer"],
                "remark": row["remark"] or "",
                "proofs": proofs_map.get(row["id"], []),
            }
        )

    data.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
    return data


def get_board(page: int, size: int) -> dict:
    data = _build_records(include_rejected=False)
    page_items, total_pages = paginate_items(data, page, size)

    return {
        "total_balance": cents_to_money(get_total_balance_cents()),
        "list": page_items,
        "total_pages": total_pages,
    }


def get_records(page: int, size: int) -> dict:
    data = _build_records(include_rejected=True)
    page_items, total_pages = paginate_items(data, page, size)
    return {
        "list": page_items,
        "total_pages": total_pages,
    }


def delete_record(record_type: str, record_id: int, upload_dir: Path) -> None:
    db = get_db()
    if record_type == "collect":
        cur = db.execute("DELETE FROM collect_records WHERE id = ?", (record_id,))
        if cur.rowcount == 0:
            raise APIError("Collect record not found", 404)
        db.commit()
        return

    if record_type == "income":
        cur = db.execute("DELETE FROM income_records WHERE id = ?", (record_id,))
        if cur.rowcount == 0:
            raise APIError("Income record not found", 404)
        db.commit()
        return

    if record_type == "expense":
        proofs = db.execute(
            "SELECT file_path FROM expense_proofs WHERE expense_id = ?",
            (record_id,),
        ).fetchall()
        cur = db.execute("DELETE FROM expense_records WHERE id = ?", (record_id,))
        if cur.rowcount == 0:
            raise APIError("Expense record not found", 404)
        db.commit()
        for row in proofs:
            delete_file_if_exists(upload_dir / row["file_path"])
        return

    raise APIError("record type must be collect, income, or expense", 400)
