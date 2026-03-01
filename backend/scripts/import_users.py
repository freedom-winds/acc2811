from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path

from werkzeug.security import generate_password_hash


def parse_args() -> argparse.Namespace:
    base = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Import users from CSV")
    parser.add_argument("--db", default=str(base / "data" / "app.db"), help="SQLite database path")
    parser.add_argument("--csv", default=str(base / "import_users.csv"), help="CSV file path")
    return parser.parse_args()


def normalize_row(row: dict[str, str] | list[str]) -> tuple[str, str, str]:
    if isinstance(row, dict):
        username = (row.get("username") or "").strip()
        password = (row.get("password") or "").strip()
        role = (row.get("role") or "").strip()
        return username, password, role

    values = [item.strip() for item in row]
    if len(values) < 3:
        return "", "", ""
    return values[0], values[1], values[2]


def main() -> int:
    args = parse_args()
    db_path = Path(args.db)
    csv_path = Path(args.csv)

    if not csv_path.exists():
        print(f"CSV not found: {csv_path}")
        return 1

    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    success = 0
    failed = 0

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not {"username", "password", "role"}.issubset(set(reader.fieldnames)):
            f.seek(0)
            reader_plain = csv.reader(f)
            for idx, row in enumerate(reader_plain, start=1):
                username, password, role = normalize_row(row)
                if not username and idx == 1 and row and row[0].lower() == "username":
                    continue
                if role not in {"admin", "user"} or not username or not password:
                    print(f"[line {idx}] invalid row")
                    failed += 1
                    continue
                try:
                    conn.execute(
                        """
                        INSERT INTO users (username, password_hash, role, pwd_changed)
                        VALUES (?, ?, ?, 0)
                        """,
                        (username, generate_password_hash(password), role),
                    )
                    success += 1
                except sqlite3.IntegrityError as exc:
                    print(f"[line {idx}] failed for {username}: {exc}")
                    failed += 1
        else:
            for idx, row in enumerate(reader, start=2):
                username, password, role = normalize_row(row)
                if role not in {"admin", "user"} or not username or not password:
                    print(f"[line {idx}] invalid row")
                    failed += 1
                    continue
                try:
                    conn.execute(
                        """
                        INSERT INTO users (username, password_hash, role, pwd_changed)
                        VALUES (?, ?, ?, 0)
                        """,
                        (username, generate_password_hash(password), role),
                    )
                    success += 1
                except sqlite3.IntegrityError as exc:
                    print(f"[line {idx}] failed for {username}: {exc}")
                    failed += 1

    conn.commit()
    conn.close()
    print(f"Import finished. success={success}, failed={failed}")
    return 0 if failed == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
