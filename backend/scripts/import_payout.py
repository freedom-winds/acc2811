from __future__ import annotations

import argparse
import csv
import shutil
import sqlite3
import uuid
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path


ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}


def parse_args() -> argparse.Namespace:
    base = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Import payout records from CSV")
    parser.add_argument("--db", default=str(base / "data" / "app.db"), help="SQLite database path")
    parser.add_argument("--csv", default=str(base / "import_payout.csv"), help="CSV file path")
    parser.add_argument("--uploads", default=str(base / "uploads"), help="Upload directory")
    return parser.parse_args()


def parse_date(value: str) -> str:
    return datetime.strptime(value.strip(), "%Y-%m-%d").date().isoformat()


def to_cents(value: str) -> int:
    amount = Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if amount < 0:
        raise ValueError("amount must be >= 0")
    return int(amount * 100)


def unique_name(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    stem = path.stem or "proof"
    suffix = uuid.uuid4().hex[:12]
    return f"{stem}_{suffix}.{ext}" if ext else f"{stem}_{suffix}"


def find_creator_user(conn: sqlite3.Connection) -> int:
    row = conn.execute("SELECT id FROM users WHERE role = 'super' ORDER BY id ASC LIMIT 1").fetchone()
    if row:
        return int(row[0])
    row = conn.execute("SELECT id FROM users ORDER BY id ASC LIMIT 1").fetchone()
    if row:
        return int(row[0])
    raise RuntimeError("No users found. Create at least one user before importing payout records.")


def read_rows(csv_path: Path) -> list[list[str]]:
    rows: list[list[str]] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        for row in reader:
            rows.append([item.strip() for item in row])
    return rows


def main() -> int:
    args = parse_args()
    db_path = Path(args.db)
    csv_path = Path(args.csv)
    uploads_dir = Path(args.uploads)

    if not csv_path.exists():
        print(f"CSV not found: {csv_path}")
        return 1

    uploads_dir.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    try:
        creator_id = find_creator_user(conn)
    except RuntimeError as exc:
        print(str(exc))
        return 1

    rows = read_rows(csv_path)
    success = 0
    failed = 0

    for idx, row in enumerate(rows, start=1):
        if idx == 1 and row and row[0].lower() == "date":
            continue

        if len(row) < 5:
            print(f"[line {idx}] expected 5 columns: date,payer,content,image_folder,amount")
            failed += 1
            continue

        date_raw, payer, content, folder_raw, amount_raw = row[:5]

        if not payer or not content:
            print(f"[line {idx}] payer/content cannot be empty")
            failed += 1
            continue

        folder = Path(folder_raw)
        if not folder.is_absolute():
            folder = (csv_path.parent / folder).resolve()
        if not folder.exists() or not folder.is_dir():
            print(f"[line {idx}] image folder not found: {folder}")
            failed += 1
            continue

        try:
            date_value = parse_date(date_raw)
            amount_cents = to_cents(amount_raw)
        except (ValueError, InvalidOperation) as exc:
            print(f"[line {idx}] invalid date/amount: {exc}")
            failed += 1
            continue

        images = [
            p
            for p in sorted(folder.iterdir())
            if p.is_file() and p.suffix.lower().lstrip(".") in ALLOWED_EXTENSIONS
        ]
        if not 1 <= len(images) <= 9:
            print(f"[line {idx}] image count must be 1..9, got {len(images)}")
            failed += 1
            continue

        copied_files: list[str] = []
        try:
            for image in images:
                target_name = unique_name(image)
                shutil.copy2(image, uploads_dir / target_name)
                copied_files.append(target_name)

            cur = conn.execute(
                """
                INSERT INTO expense_records (date, payer, content, remark, amount_cents, status, created_by)
                VALUES (?, ?, ?, '', ?, 1, ?)
                """,
                (date_value, payer, content, amount_cents, creator_id),
            )
            expense_id = cur.lastrowid

            for order, filename in enumerate(copied_files):
                conn.execute(
                    "INSERT INTO expense_proofs (expense_id, file_path, sort_order) VALUES (?, ?, ?)",
                    (expense_id, filename, order),
                )

            conn.commit()
            success += 1
        except Exception as exc:
            conn.rollback()
            for name in copied_files:
                path = uploads_dir / name
                if path.exists():
                    path.unlink(missing_ok=True)
            print(f"[line {idx}] import failed: {exc}")
            failed += 1

    conn.close()
    print(f"Import finished. success={success}, failed={failed}")
    return 0 if failed == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
