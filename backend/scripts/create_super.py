from __future__ import annotations

import argparse
import getpass
import sqlite3
from pathlib import Path

from werkzeug.security import generate_password_hash


def parse_args() -> argparse.Namespace:
    base = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Create super user")
    parser.add_argument("--db", default=str(base / "data" / "app.db"), help="SQLite database path")
    return parser.parse_args()


def prompt_non_empty(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty")


def main() -> int:
    args = parse_args()
    db_path = Path(args.db)

    username = prompt_non_empty("Super username: ")
    password = getpass.getpass("Super password: ")
    password_confirm = getpass.getpass("Confirm password: ")

    if len(password) < 8:
        print("Password must be at least 8 characters")
        return 1
    if password != password_confirm:
        print("Passwords do not match")
        return 1

    conn = sqlite3.connect(db_path)

    try:
        conn.execute(
            """
            INSERT INTO users (username, password_hash, role, pwd_changed)
            VALUES (?, ?, 'super', 1)
            """,
            (username, generate_password_hash(password)),
        )
        conn.commit()
        print(f"Super user created: {username}")
        return 0
    except sqlite3.IntegrityError as exc:
        print(f"Create failed: {exc}")
        return 2
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
