from __future__ import annotations

import os
from pathlib import Path


class Config:
    BASE_DIR = Path(__file__).resolve().parent.parent
    DATABASE_PATH = Path(os.getenv("DATABASE_PATH", BASE_DIR / "data" / "app.db"))
    UPLOAD_FOLDER = Path(os.getenv("UPLOAD_FOLDER", BASE_DIR / "uploads"))
    LOG_FILE = Path(os.getenv("LOG_FILE", BASE_DIR / "logs" / "app.log"))

    SECRET_KEY = os.getenv("SECRET_KEY", "change-me")
    JWT_EXPIRES_MINUTES = int(os.getenv("JWT_EXPIRES_MINUTES", "1440"))
    JWT_ALGORITHM = "HS256"

    MAX_CONTENT_LENGTH = 20 * 1024 * 1024
    ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    JSON_AS_ASCII = False
