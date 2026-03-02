from __future__ import annotations

from pathlib import Path

from flask import Blueprint, current_app, g, request

from app.errors import APIError
from app.middleware import admin_or_super_required, login_required, super_required
from app.services import fund_service
from app.utils.files import delete_file_if_exists, save_upload_file
from app.utils.money import money_to_cents
from app.utils.response import success_response
from app.utils.validators import date_or_today, parse_date, parse_page_size, parse_int, require_fields

bp = Blueprint("funds", __name__, url_prefix="/api/v1/funds")


def _proof_to_url(filename: str) -> str:
    return f"/uploads/{filename}"


def _with_proof_urls(expense: dict) -> dict:
    data = dict(expense)
    data["proofs"] = [_proof_to_url(name) for name in expense.get("proofs", [])]
    return data


@bp.get("/board")
@login_required
def board():
    page, size = parse_page_size(request.args.get("page"), request.args.get("size"))
    result = fund_service.get_board(page, size)

    for item in result["list"]:
        if item.get("type") == "expense":
            item["proofs"] = [_proof_to_url(name) for name in item.get("proofs", [])]

    return success_response(result)


@bp.get("/records")
@super_required
def records():
    page, size = parse_page_size(request.args.get("page"), request.args.get("size"))
    result = fund_service.get_records(page, size)

    for item in result["list"]:
        if item.get("type") == "expense":
            item["proofs"] = [_proof_to_url(name) for name in item.get("proofs", [])]

    return success_response(result)


@bp.post("/expense")
@admin_or_super_required
def create_expense():
    form = request.form

    date_value = parse_date(form.get("date", ""))
    content = (form.get("content") or "").strip()
    if not content:
        raise APIError("content is required", 400)

    payer = (form.get("payer") or "").strip() or g.current_user["username"]
    remark = (form.get("remark") or "").strip()
    amount_cents = money_to_cents(form.get("amount"), "amount")

    files = request.files.getlist("proofs")
    if not 1 <= len(files) <= 9:
        raise APIError("proofs must contain between 1 and 9 images", 400)

    upload_dir: Path = current_app.config["UPLOAD_FOLDER"]
    saved_files: list[str] = []

    try:
        for file in files:
            saved_files.append(
                save_upload_file(file, upload_dir, current_app.config["ALLOWED_IMAGE_EXTENSIONS"])
            )

        created = fund_service.create_expense(
            date_value=date_value,
            payer=payer,
            content=content,
            remark=remark,
            amount_cents=amount_cents,
            status=0,
            created_by=g.current_user["id"],
            proof_filenames=saved_files,
        )
    except Exception:
        for filename in saved_files:
            delete_file_if_exists(upload_dir / filename)
        raise

    return success_response(_with_proof_urls(created), "expense created")


@bp.put("/expense/<int:expense_id>")
@super_required
def update_expense(expense_id: int):
    existing = fund_service.get_expense(expense_id)
    old_proofs = existing["proofs"]

    if "retain_proofs" in request.form:
        retained_requested = set(request.form.getlist("retain_proofs"))
        retained = [name for name in old_proofs if name in retained_requested]
    else:
        retained = list(old_proofs)

    date_value = parse_date(request.form.get("date")) if "date" in request.form else existing["date"]
    if "payer" in request.form:
        payer = (request.form.get("payer") or "").strip() or g.current_user["username"]
    else:
        payer = existing["payer"]

    if "content" in request.form:
        content = (request.form.get("content") or "").strip()
        if not content:
            raise APIError("content cannot be empty", 400)
    else:
        content = existing["content"]

    remark = (request.form.get("remark") or "").strip() if "remark" in request.form else existing["remark"]

    if "amount" in request.form:
        amount_cents = money_to_cents(request.form.get("amount"), "amount")
    else:
        amount_cents = money_to_cents(existing["amount"], "amount")

    upload_dir: Path = current_app.config["UPLOAD_FOLDER"]
    new_files = request.files.getlist("proofs")
    saved_new_files: list[str] = []

    try:
        for file in new_files:
            saved_new_files.append(
                save_upload_file(file, upload_dir, current_app.config["ALLOWED_IMAGE_EXTENSIONS"])
            )

        final_proofs = retained + saved_new_files
        if not 1 <= len(final_proofs) <= 9:
            raise APIError("proofs must contain between 1 and 9 images", 400)

        updated = fund_service.update_expense(
            expense_id,
            date_value=date_value,
            payer=payer,
            content=content,
            remark=remark,
            amount_cents=amount_cents,
            final_proofs=final_proofs,
        )
    except Exception:
        for filename in saved_new_files:
            delete_file_if_exists(upload_dir / filename)
        raise

    removed = set(old_proofs) - set(retained)
    for filename in removed:
        delete_file_if_exists(upload_dir / filename)

    return success_response(_with_proof_urls(updated), "expense updated")


@bp.patch("/expense/<int:expense_id>/status")
@super_required
def patch_expense_status(expense_id: int):
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["status"])
    status = parse_int(payload["status"], "status", 0)
    if status not in {0, 1, 2}:
        raise APIError("status must be 0, 1, or 2", 400)

    updated = fund_service.set_expense_status(expense_id, status)
    return success_response(_with_proof_urls(updated), "expense status updated")


@bp.post("/income")
@super_required
def create_income():
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["amount", "income_type"])
    date_value = date_or_today(payload.get("date"))
    amount_cents = money_to_cents(payload["amount"], "amount")

    created = fund_service.create_income(
        date_value=date_value,
        amount_cents=amount_cents,
        income_type=payload["income_type"],
        created_by=g.current_user["id"],
    )
    return success_response(created, "income created")


@bp.put("/income/<int:record_id>")
@super_required
def update_income(record_id: int):
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["amount", "income_type"])
    date_value = date_or_today(payload.get("date"))
    amount_cents = money_to_cents(payload["amount"], "amount")

    updated = fund_service.update_income(
        record_id=record_id,
        date_value=date_value,
        amount_cents=amount_cents,
        income_type=payload["income_type"],
    )
    return success_response(updated, "income updated")


@bp.post("/collect")
@super_required
def create_collect():
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["attendees", "per_capita", "online_amount", "offline_amount"])

    date_value = date_or_today(payload.get("date"))
    attendees = parse_int(payload["attendees"], "attendees", 1)
    per_capita_cents = money_to_cents(payload["per_capita"], "per_capita")
    online_amount_cents = money_to_cents(payload["online_amount"], "online_amount")
    offline_amount_cents = money_to_cents(payload["offline_amount"], "offline_amount")

    created = fund_service.create_collect(
        date_value=date_value,
        attendees=attendees,
        per_capita_cents=per_capita_cents,
        online_amount_cents=online_amount_cents,
        offline_amount_cents=offline_amount_cents,
        created_by=g.current_user["id"],
    )
    return success_response(created, "collect created")


@bp.put("/collect/<int:record_id>")
@super_required
def update_collect(record_id: int):
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["attendees", "per_capita", "online_amount", "offline_amount"])

    date_value = date_or_today(payload.get("date"))
    attendees = parse_int(payload["attendees"], "attendees", 1)
    per_capita_cents = money_to_cents(payload["per_capita"], "per_capita")
    online_amount_cents = money_to_cents(payload["online_amount"], "online_amount")
    offline_amount_cents = money_to_cents(payload["offline_amount"], "offline_amount")

    updated = fund_service.update_collect(
        record_id=record_id,
        date_value=date_value,
        attendees=attendees,
        per_capita_cents=per_capita_cents,
        online_amount_cents=online_amount_cents,
        offline_amount_cents=offline_amount_cents,
    )
    return success_response(updated, "collect updated")


@bp.delete("/record/<record_type>/<int:record_id>")
@super_required
def delete_record(record_type: str, record_id: int):
    fund_service.delete_record(record_type, record_id, current_app.config["UPLOAD_FOLDER"])
    return success_response({}, "record deleted")
