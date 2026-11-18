import base64
import binascii
import hashlib
import secrets
from datetime import datetime, timezone
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import AdminSession, AdminUser

PASSWORD_ITERATIONS = 600_000


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS)
    return f"pbkdf2_sha256${PASSWORD_ITERATIONS}${base64.b64encode(salt).decode()}${base64.b64encode(digest).decode()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, count, encoded_salt, encoded_digest = stored_hash.split("$")
        if algorithm != "pbkdf2_sha256" or int(count) != PASSWORD_ITERATIONS:
            return False
        salt = base64.b64decode(encoded_salt, validate=True)
        expected = base64.b64decode(encoded_digest, validate=True)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS)
        return secrets.compare_digest(actual, expected)
    except (ValueError, TypeError, binascii.Error):
        return False


def hash_session_token(token: str) -> str:
    return hashlib.sha256(token.encode("ascii")).hexdigest()


def require_admin_session(
    session: Annotated[Session, Depends(get_session)],
    authorization: Annotated[str | None, Header()] = None,
) -> AdminSession:
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() == "bearer" and token and token.isascii() and len(token) <= 128:
        admin_session = session.get(AdminSession, hash_session_token(token))
        if admin_session and admin_session.expires_at > datetime.now(timezone.utc):
            user = session.get(AdminUser, admin_session.user_id)
            if user and user.is_active:
                return admin_session
    raise HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        "로그인이 필요합니다.",
        headers={"WWW-Authenticate": "Bearer"},
    )
