from __future__ import annotations

from flask import Blueprint, send_file, request

from app.middleware import super_required
from app.services.export_service import build_excel
from app.utils.response import success_response
from app.utils.validators import parse_date
from app.errors import APIError

bp = Blueprint("export", __name__, url_prefix="/api/v1/export")


@bp.get("/excel")
@super_required
def export_excel():
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    if not start_date or not end_date:
        raise APIError("start_date and end_date are required", 400)

    start = parse_date(start_date, "start_date")
    end = parse_date(end_date, "end_date")
    if end < start:
        raise APIError("end_date must be >= start_date", 400)

    stream = build_excel(start, end)
    filename = f"fund_report_{start}_{end}.xlsx"
    return send_file(
        stream,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
