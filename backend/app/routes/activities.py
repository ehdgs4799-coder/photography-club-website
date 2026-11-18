from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.activity_schemas import ActivityRead, ActivityWrite
from app.auth import require_admin_session
from app.db import get_session
from app.models import ActivityPhoto, ActivityPost

public_router = APIRouter(prefix="/api/activities", tags=["activities"])
admin_router = APIRouter(
    prefix="/api/admin/activities",
    tags=["admin activities"],
    dependencies=[Depends(require_admin_session)],
)


def get_post(session: Session, post_id: int) -> ActivityPost | None:
    return session.scalar(select(ActivityPost).options(selectinload(ActivityPost.photos)).where(ActivityPost.id == post_id))


def fill_post(post: ActivityPost, payload: ActivityWrite) -> None:
    post.title = payload.title
    post.published_at = payload.published_at
    post.summary = payload.summary
    post.is_published = payload.is_published
    post.photos = [
        ActivityPhoto(position=index, src=photo.src, alt=photo.alt)
        for index, photo in enumerate(payload.photos)
    ]


@public_router.get("", response_model=list[ActivityRead])
def list_public_activities(session: Annotated[Session, Depends(get_session)]) -> list[ActivityPost]:
    statement = (
        select(ActivityPost)
        .options(selectinload(ActivityPost.photos))
        .where(ActivityPost.is_published.is_(True))
        .order_by(ActivityPost.published_at.desc(), ActivityPost.id.desc())
    )
    return list(session.scalars(statement))


@public_router.get("/{post_id}", response_model=ActivityRead)
def get_public_activity(post_id: int, session: Annotated[Session, Depends(get_session)]) -> ActivityPost:
    post = get_post(session, post_id)
    if post is None or not post.is_published:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "활동 기록을 찾을 수 없습니다.")
    return post


@admin_router.get("", response_model=list[ActivityRead])
def list_admin_activities(session: Annotated[Session, Depends(get_session)]) -> list[ActivityPost]:
    statement = select(ActivityPost).options(selectinload(ActivityPost.photos)).order_by(ActivityPost.published_at.desc(), ActivityPost.id.desc())
    return list(session.scalars(statement))


@admin_router.get("/{post_id}", response_model=ActivityRead)
def get_admin_activity(post_id: int, session: Annotated[Session, Depends(get_session)]) -> ActivityPost:
    post = get_post(session, post_id)
    if post is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "활동 기록을 찾을 수 없습니다.")
    return post


@admin_router.post("", response_model=ActivityRead, status_code=status.HTTP_201_CREATED)
def create_activity(payload: ActivityWrite, session: Annotated[Session, Depends(get_session)]) -> ActivityPost:
    post = ActivityPost()
    fill_post(post, payload)
    session.add(post)
    session.commit()
    return get_post(session, post.id)


@admin_router.put("/{post_id}", response_model=ActivityRead)
def update_activity(post_id: int, payload: ActivityWrite, session: Annotated[Session, Depends(get_session)]) -> ActivityPost:
    post = get_post(session, post_id)
    if post is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "활동 기록을 찾을 수 없습니다.")
    post.photos.clear()
    session.flush()
    fill_post(post, payload)
    session.commit()
    return get_post(session, post.id)


@admin_router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_activity(post_id: int, session: Annotated[Session, Depends(get_session)]) -> None:
    post = get_post(session, post_id)
    if post is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "활동 기록을 찾을 수 없습니다.")
    session.delete(post)
    session.commit()
