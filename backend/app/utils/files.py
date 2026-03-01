from __future__ import annotations

import os
import uuid
from pathlib import Path

from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from app.errors import APIError


def _get_extension(filename: str) -> str:
    if "." not in filename:
        return ""
    return filename.rsplit(".", 1)[1].lower()


def ensure_allowed_image(file: FileStorage, allowed_extensions: set[str]) -> None:
    ext = _get_extension(file.filename or "")
    if not ext or ext not in allowed_extensions:
        raise APIError("Only jpg/jpeg/png/webp files are allowed", 400)


def unique_filename(original_name: str) -> str:
    ext = _get_extension(original_name)
    base = secure_filename(original_name.rsplit(".", 1)[0]) or "proof"
    suffix = uuid.uuid4().hex[:12]
    if ext:
        return f"{base}_{suffix}.{ext}"
    return f"{base}_{suffix}"


def save_upload_file(file: FileStorage, upload_dir: Path, allowed_extensions: set[str]) -> str:
    ensure_allowed_image(file, allowed_extensions)
    upload_dir.mkdir(parents=True, exist_ok=True)
    filename = unique_filename(file.filename or "proof")
    path = upload_dir / filename
    file.save(path)
    return filename


def delete_file_if_exists(path: Path) -> None:
    try:
        if path.exists() and path.is_file():
            os.remove(path)
    except OSError:
        # Keep API behavior stable even if a stale file cannot be deleted.
        pass
