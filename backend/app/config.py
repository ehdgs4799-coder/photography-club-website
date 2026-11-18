import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def get_database_url() -> str:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL 환경변수를 설정해 주세요.")
    return database_url


def get_cors_origins() -> list[str]:
    return [origin.strip() for origin in os.getenv("CORS_ORIGINS", "").split(",") if origin.strip()]


def get_media_dir() -> Path:
    configured = Path(os.getenv("MEDIA_DIR", "uploads"))
    if configured.is_absolute():
        return configured
    return Path(__file__).resolve().parents[1] / configured
