from __future__ import annotations

import argparse
import re
import shutil
import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path, PurePosixPath


@dataclass
class LegacyExpense:
    legacy_id: int
    title: str
    amount: Decimal
    purchaser: str
    purchase_time: str | None
    reason: str | None
    remark: str | None
    reimbursed: int
    status: str
    created_at: str | None
    updated_at: str | None


def parse_args() -> argparse.Namespace:
    script_dir = Path(__file__).resolve().parent
    backend_dir = script_dir.parent
    repo_dir = backend_dir.parent

    parser = argparse.ArgumentParser(
        description="Import old expense items from old.sql into new SQLite backend."
    )
    parser.add_argument("--db", default=str(backend_dir / "data" / "app.db"), help="SQLite database path")
    parser.add_argument("--sql", default=str(repo_dir / "old.sql"), help="Path to old SQL dump file")
    parser.add_argument(
        "--source-root",
        default=str(repo_dir),
        help="Root path used to resolve old file paths (e.g. expense/2/xxx.jpg)",
    )
    parser.add_argument("--uploads", default=str(backend_dir / "uploads"), help="New upload directory")
    parser.add_argument("--created-by", default=None, help="Username to use as created_by for imported records")
    parser.add_argument(
        "--fail-on-missing-files",
        action="store_true",
        help="Abort one record when any proof file is missing",
    )
    parser.add_argument("--dry-run", action="store_true", help="Only parse and report, do not write DB/files")
    return parser.parse_args()


def decode_mysql_string(value: str) -> str:
    # Decode common MySQL backslash escapes.
    mapping = {
        "0": "\0",
        "b": "\b",
        "n": "\n",
        "r": "\r",
        "t": "\t",
        "Z": "\x1a",
        "\\": "\\",
        "'": "'",
        '"': '"',
    }
    out: list[str] = []
    i = 0
    while i < len(value):
        ch = value[i]
        if ch == "\\" and i + 1 < len(value):
            nxt = value[i + 1]
            out.append(mapping.get(nxt, nxt))
            i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def parse_token(token: str):
    if token.upper() == "NULL":
        return None
    if len(token) >= 2 and token[0] == "'" and token[-1] == "'":
        return decode_mysql_string(token[1:-1])
    return token


def parse_values_block(block: str) -> list[list[object]]:
    rows: list[list[object]] = []
    i = 0
    n = len(block)

    while i < n:
        if block[i] != "(":
            i += 1
            continue

        i += 1
        row: list[object] = []
        token_chars: list[str] = []
        in_quote = False
        escape = False
        depth = 1

        while i < n and depth > 0:
            ch = block[i]

            if in_quote:
                token_chars.append(ch)
                if escape:
                    escape = False
                elif ch == "\\":
                    escape = True
                elif ch == "'":
                    in_quote = False
                i += 1
                continue

            if ch == "'":
                in_quote = True
                token_chars.append(ch)
                i += 1
                continue

            if ch == "(":
                depth += 1
                token_chars.append(ch)
                i += 1
                continue

            if ch == ")":
                depth -= 1
                if depth == 0:
                    token = "".join(token_chars).strip()
                    row.append(parse_token(token))
                    token_chars = []
                    i += 1
                    break
                token_chars.append(ch)
                i += 1
                continue

            if ch == "," and depth == 1:
                token = "".join(token_chars).strip()
                row.append(parse_token(token))
                token_chars = []
                i += 1
                continue

            token_chars.append(ch)
            i += 1

        rows.append(row)

    return rows


def extract_insert_blocks(sql_text: str, table: str) -> list[str]:
    pattern = re.compile(rf"INSERT INTO `{re.escape(table)}` VALUES\s*(.*?);", re.IGNORECASE | re.DOTALL)
    return [m.group(1) for m in pattern.finditer(sql_text)]


def load_legacy_expenses(sql_text: str) -> dict[int, LegacyExpense]:
    expenses: dict[int, LegacyExpense] = {}
    for block in extract_insert_blocks(sql_text, "expense_items"):
        for row in parse_values_block(block):
            if len(row) < 16:
                continue
            legacy_id = int(str(row[0]))
            title = str(row[3] or "").strip()
            purchaser = str(row[6] or "").strip()
            try:
                amount = Decimal(str(row[5] or "0")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            except (InvalidOperation, ValueError):
                amount = Decimal("0.00")

            reimbursed = int(str(row[10] or "0"))
            status = str(row[12] or "").strip().upper()

            expenses[legacy_id] = LegacyExpense(
                legacy_id=legacy_id,
                title=title,
                amount=amount,
                purchaser=purchaser,
                purchase_time=str(row[7]) if row[7] else None,
                reason=str(row[8]) if row[8] else None,
                remark=str(row[9]) if row[9] else None,
                reimbursed=reimbursed,
                status=status,
                created_at=str(row[14]) if row[14] else None,
                updated_at=str(row[15]) if row[15] else None,
            )
    return expenses


def load_legacy_expense_files(sql_text: str) -> dict[int, list[str]]:
    mapping: dict[int, list[tuple[int, str]]] = {}

    for block in extract_insert_blocks(sql_text, "files"):
        for row in parse_values_block(block):
            if len(row) < 12:
                continue
            item_type = str(row[2] or "").strip().lower()
            if item_type != "expense":
                continue
            file_id = int(str(row[0]))
            legacy_expense_id = int(str(row[3]))
            path = str(row[6] or "").strip()
            if not path:
                continue
            mapping.setdefault(legacy_expense_id, []).append((file_id, path))

    out: dict[int, list[str]] = {}
    for expense_id, pairs in mapping.items():
        pairs.sort(key=lambda x: x[0])
        out[expense_id] = [path for _, path in pairs]
    return out


def resolve_created_by(conn: sqlite3.Connection, created_by_username: str | None) -> int:
    if created_by_username:
        row = conn.execute("SELECT id FROM users WHERE username = ?", (created_by_username,)).fetchone()
        if row:
            return int(row[0])
        raise RuntimeError(f"created_by user not found: {created_by_username}")

    row = conn.execute("SELECT id FROM users WHERE role = 'super' ORDER BY id ASC LIMIT 1").fetchone()
    if row:
        return int(row[0])

    row = conn.execute("SELECT id FROM users WHERE role = 'admin' ORDER BY id ASC LIMIT 1").fetchone()
    if row:
        return int(row[0])

    row = conn.execute("SELECT id FROM users ORDER BY id ASC LIMIT 1").fetchone()
    if row:
        return int(row[0])

    raise RuntimeError("No users found in new DB. Import users first.")


def ensure_map_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS legacy_expense_import_map (
            legacy_expense_id INTEGER PRIMARY KEY,
            new_expense_id INTEGER NOT NULL,
            imported_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
        """
    )
    conn.commit()


def normalize_date(raw_dt: str | None) -> str:
    if not raw_dt:
        return datetime.now().date().isoformat()
    value = raw_dt.strip()
    if len(value) >= 10:
        return value[:10]
    return datetime.now().date().isoformat()


def status_to_new(status: str, reimbursed: int) -> int:
    if status == "REJECTED":
        return 2
    if status == "REIMBURSED" or reimbursed == 1:
        return 1
    return 0


def build_remark(reason: str | None, remark: str | None) -> str:
    parts: list[str] = []
    for item in (reason, remark):
        text = (item or "").strip()
        if text and text not in parts:
            parts.append(text)
    return " | ".join(parts)


def to_cents(amount: Decimal) -> int:
    return int((amount * 100).to_integral_value(rounding=ROUND_HALF_UP))


def unique_upload_name(legacy_id: int, source_path: Path) -> str:
    ext = source_path.suffix.lower() or ".jpg"
    return f"legacy_{legacy_id}_{uuid.uuid4().hex[:12]}{ext}"


def import_old_expenses(
    *,
    db_path: Path,
    sql_path: Path,
    source_root: Path,
    uploads_dir: Path,
    created_by_username: str | None,
    fail_on_missing_files: bool,
    dry_run: bool,
) -> int:
    if not sql_path.exists():
        print(f"SQL dump not found: {sql_path}")
        return 1

    sql_text = sql_path.read_text(encoding="utf-8", errors="replace")
    expenses = load_legacy_expenses(sql_text)
    file_map = load_legacy_expense_files(sql_text)

    if not expenses:
        print("No expense_items found in old SQL.")
        return 1

    print(f"Parsed legacy expenses: {len(expenses)}")
    print(f"Parsed legacy expense file links: {sum(len(v) for v in file_map.values())}")

    if dry_run:
        print("Dry-run mode enabled. No database or file changes will be made.")

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")

    ensure_map_table(conn)

    try:
        created_by = resolve_created_by(conn, created_by_username)
    except RuntimeError as exc:
        print(str(exc))
        return 1

    uploads_dir.mkdir(parents=True, exist_ok=True)

    success = 0
    skipped = 0
    failed = 0

    for legacy_id in sorted(expenses.keys()):
        exp = expenses[legacy_id]

        already = conn.execute(
            "SELECT new_expense_id FROM legacy_expense_import_map WHERE legacy_expense_id = ?",
            (legacy_id,),
        ).fetchone()
        if already:
            skipped += 1
            continue

        proof_paths = file_map.get(legacy_id, [])
        copied_names: list[str] = []
        missing_paths: list[str] = []

        for rel_path in proof_paths:
            src = source_root / PurePosixPath(rel_path)
            if not src.exists() or not src.is_file():
                missing_paths.append(rel_path)
                continue
            if dry_run:
                copied_names.append(f"dryrun_{src.name}")
                continue
            target_name = unique_upload_name(legacy_id, src)
            shutil.copy2(src, uploads_dir / target_name)
            copied_names.append(target_name)

        if missing_paths and fail_on_missing_files:
            failed += 1
            print(f"[legacy {legacy_id}] skipped due to missing files: {missing_paths}")
            continue

        if dry_run:
            success += 1
            continue

        record_date = normalize_date(exp.purchase_time or exp.created_at)
        content = exp.title or f"legacy expense {legacy_id}"
        payer = exp.purchaser or "legacy_import"
        remark = build_remark(exp.reason, exp.remark)
        amount_cents = to_cents(exp.amount)
        status = status_to_new(exp.status, exp.reimbursed)
        created_at = exp.created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        updated_at = exp.updated_at or created_at

        try:
            cur = conn.execute(
                """
                INSERT INTO expense_records
                (date, payer, content, remark, amount_cents, status, created_by, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record_date,
                    payer,
                    content,
                    remark,
                    amount_cents,
                    status,
                    created_by,
                    created_at,
                    updated_at,
                ),
            )
            new_expense_id = int(cur.lastrowid)

            for idx, filename in enumerate(copied_names):
                conn.execute(
                    "INSERT INTO expense_proofs (expense_id, file_path, sort_order, created_at) VALUES (?, ?, ?, ?)",
                    (new_expense_id, filename, idx, created_at),
                )

            conn.execute(
                "INSERT INTO legacy_expense_import_map (legacy_expense_id, new_expense_id) VALUES (?, ?)",
                (legacy_id, new_expense_id),
            )
            conn.commit()
            success += 1
            if missing_paths:
                print(f"[legacy {legacy_id}] imported with missing files: {missing_paths}")
        except Exception as exc:
            conn.rollback()
            for filename in copied_names:
                path = uploads_dir / filename
                if path.exists():
                    path.unlink(missing_ok=True)
            failed += 1
            print(f"[legacy {legacy_id}] import failed: {exc}")

    conn.close()

    print("Import completed.")
    print(f"success={success}, skipped={skipped}, failed={failed}")
    return 0 if failed == 0 else 2


def main() -> int:
    args = parse_args()
    return import_old_expenses(
        db_path=Path(args.db),
        sql_path=Path(args.sql),
        source_root=Path(args.source_root),
        uploads_dir=Path(args.uploads),
        created_by_username=args.created_by,
        fail_on_missing_files=args.fail_on_missing_files,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    raise SystemExit(main())
