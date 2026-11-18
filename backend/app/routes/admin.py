import hashlib
import math
import secrets
from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.auth import hash_password, hash_session_token, require_admin_session, verify_password
from app.db import get_session
from app.models import AdminLoginThrottle, AdminSession, AdminUser
from app.schemas import AdminLogin, AdminSessionRead, AdminUserRead

router = APIRouter(prefix="/api/admin", tags=["admin"])
SESSION_LIFETIME = timedelta(hours=8)
LOGIN_WINDOW = timedelta(minutes=15)
LOGIN_BLOCK = timedelta(minutes=1)
MAX_FAILED_LOGINS = 5
DUMMY_HASH = hash_password("invalid-account-placeholder")


@router.post("/login", response_model=AdminSessionRead)
def login(payload: AdminLogin, session: Annotated[Session, Depends(get_session)]) -> AdminSessionRead:
    now = datetime.now(timezone.utc)
    username_hash = hashlib.sha256(payload.username.encode("utf-8")).hexdigest()
    session.execute(delete(AdminLoginThrottle).where(AdminLoginThrottle.updated_at < now - timedelta(days=1)))
    session.execute(
        insert(AdminLoginThrottle).values(
            username_hash=username_hash,
            failed_count=0,
            window_started_at=now,
            updated_at=now,
        ).on_conflict_do_nothing(index_elements=[AdminLoginThrottle.username_hash])
    )
    throttle = session.scalar(
        select(AdminLoginThrottle).where(AdminLoginThrottle.username_hash == username_hash).with_for_update()
    )
    assert throttle is not None
    if (throttle.blocked_until and throttle.blocked_until <= now) or (
        throttle.blocked_until is None and now - throttle.window_started_at >= LOGIN_WINDOW
    ):
        throttle.failed_count = 0
        throttle.window_started_at = now
        throttle.blocked_until = None
    if throttle.blocked_until:
        retry_after = max(1, math.ceil((throttle.blocked_until - now).total_seconds()))
        session.commit()
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            "로그인 시도가 많습니다. 잠시 후 다시 시도해 주세요.",
            headers={"Retry-After": str(retry_after)},
        )

    user = session.scalar(select(AdminUser).where(AdminUser.username == payload.username))
    if not user or not user.is_active:
        verify_password(payload.password, DUMMY_HASH)
        valid_password = False
    else:
        valid_password = verify_password(payload.password, user.password_hash)
    if not valid_password:
        throttle.failed_count += 1
        throttle.updated_at = now
        if throttle.failed_count >= MAX_FAILED_LOGINS:
            throttle.blocked_until = now + LOGIN_BLOCK
            session.commit()
            raise HTTPException(
                status.HTTP_429_TOO_MANY_REQUESTS,
                "로그인 시도가 많습니다. 잠시 후 다시 시도해 주세요.",
                headers={"Retry-After": str(math.ceil(LOGIN_BLOCK.total_seconds()))},
            )
        session.commit()
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "아이디 또는 비밀번호가 올바르지 않습니다.")

    throttle.failed_count = 0
    throttle.window_started_at = now
    throttle.blocked_until = None
    throttle.updated_at = now
    session.execute(delete(AdminSession).where(AdminSession.expires_at <= now))
    token = secrets.token_urlsafe(32)
    session.add(AdminSession(token_hash=hash_session_token(token), user_id=user.id, expires_at=now + SESSION_LIFETIME))
    session.commit()
    return AdminSessionRead(access_token=token, expires_at=now + SESSION_LIFETIME, username=user.username)


@router.get("/me", response_model=AdminUserRead)
def me(
    admin_session: Annotated[AdminSession, Depends(require_admin_session)],
    session: Annotated[Session, Depends(get_session)],
) -> AdminUser:
    user = session.get(AdminUser, admin_session.user_id)
    assert user is not None
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    admin_session: Annotated[AdminSession, Depends(require_admin_session)],
    session: Annotated[Session, Depends(get_session)],
) -> None:
    session.delete(admin_session)
    session.commit()
