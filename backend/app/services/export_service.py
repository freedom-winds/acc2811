from __future__ import annotations

from io import BytesIO

from openpyxl import Workbook

from app.db import get_db
from app.utils.money import cents_to_money


STATUS_LABELS = {
    0: "pending",
    1: "reimbursed",
    2: "rejected",
}


def build_excel(start_date: str, end_date: str) -> BytesIO:
    db = get_db()

    collect_rows = db.execute(
        """
        SELECT date, attendees, per_capita_cents, online_amount_cents, offline_amount_cents
        FROM collect_records
        WHERE date BETWEEN ? AND ?
        """,
        (start_date, end_date),
    ).fetchall()

    income_rows = db.execute(
        """
        SELECT date, amount_cents, income_type
        FROM income_records
        WHERE date BETWEEN ? AND ?
        """,
        (start_date, end_date),
    ).fetchall()

    expense_rows = db.execute(
        """
        SELECT date, content, amount_cents, status
        FROM expense_records
        WHERE date BETWEEN ? AND ?
        """,
        (start_date, end_date),
    ).fetchall()

    records: list[dict] = []

    for row in collect_rows:
        records.append(
            {
                "date": row["date"],
                "type": "collect",
                "summary": f"attendees={row['attendees']}",
                "amount": cents_to_money(row["online_amount_cents"] + row["offline_amount_cents"]),
                "status": "-",
            }
        )

    for row in income_rows:
        records.append(
            {
                "date": row["date"],
                "type": f"income:{row['income_type']}",
                "summary": "income",
                "amount": cents_to_money(row["amount_cents"]),
                "status": "-",
            }
        )

    for row in expense_rows:
        records.append(
            {
                "date": row["date"],
                "type": "expense",
                "summary": row["content"],
                "amount": cents_to_money(row["amount_cents"]),
                "status": STATUS_LABELS.get(row["status"], str(row["status"])),
            }
        )

    records.sort(key=lambda x: x["date"])

    wb = Workbook()
    ws = wb.active
    ws.title = "report"
    ws.append(["date", "type", "summary", "amount", "status"])

    for item in records:
        ws.append([item["date"], item["type"], item["summary"], item["amount"], item["status"]])

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output
