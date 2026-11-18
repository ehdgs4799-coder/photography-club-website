from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.auth import require_admin_session
from app.db import get_session
from app.exhibition_schemas import ExhibitionRead, ExhibitionWrite
from app.models import ExhibitionArtist, ExhibitionPhoto, ExhibitionPost

public_router = APIRouter(prefix="/api/exhibitions", tags=["exhibitions"])
admin_router = APIRouter(
    prefix="/api/admin/exhibitions",
    tags=["admin exhibitions"],
    dependencies=[Depends(require_admin_session)],
)

WITH_ARTISTS = selectinload(ExhibitionPost.artists).selectinload(ExhibitionArtist.photos)


def get_post(session: Session, post_id: int) -> ExhibitionPost | None:
    return session.scalar(select(ExhibitionPost).options(WITH_ARTISTS).where(ExhibitionPost.id == post_id))


def fill_post(post: ExhibitionPost, payload: ExhibitionWrite) -> None:
    post.title = payload.title
    post.published_at = payload.published_at
    post.summary = payload.summary
    post.period = payload.period
    post.venue = payload.venue
    post.is_published = payload.is_published
    for artist_index, artist in enumerate(payload.artists):
        group = ExhibitionArtist(
            position=artist_index,
            cohort=artist.cohort,
            artist=artist.artist,
            title=artist.title,
        )
        group.photos = [
            ExhibitionPhoto(position=photo_index, src=photo.src, alt=photo.alt)
            for photo_index, photo in enumerate(artist.photos)
        ]
        post.artists.append(group)


@public_router.get("", response_model=list[ExhibitionRead])
def list_public_exhibitions(session: Annotated[Session, Depends(get_session)]) -> list[ExhibitionPost]:
    statement = (
        select(ExhibitionPost)
        .options(WITH_ARTISTS)
        .where(ExhibitionPost.is_published.is_(True))
        .order_by(ExhibitionPost.published_at.desc(), ExhibitionPost.id.desc())
    )
    return list(session.scalars(statement))


@public_router.get("/{post_id}", response_model=ExhibitionRead)
def get_public_exhibition(post_id: int, session: Annotated[Session, Depends(get_session)]) -> ExhibitionPost:
    post = get_post(session, post_id)
    if post is None or not post.is_published:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "전시 게시물을 찾을 수 없습니다.")
    return post


@admin_router.get("", response_model=list[ExhibitionRead])
def list_admin_exhibitions(session: Annotated[Session, Depends(get_session)]) -> list[ExhibitionPost]:
    statement = select(ExhibitionPost).options(WITH_ARTISTS).order_by(ExhibitionPost.published_at.desc(), ExhibitionPost.id.desc())
    return list(session.scalars(statement))


@admin_router.get("/{post_id}", response_model=ExhibitionRead)
def get_admin_exhibition(post_id: int, session: Annotated[Session, Depends(get_session)]) -> ExhibitionPost:
    post = get_post(session, post_id)
    if post is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "전시 게시물을 찾을 수 없습니다.")
    return post


@admin_router.post("", response_model=ExhibitionRead, status_code=status.HTTP_201_CREATED)
def create_exhibition(payload: ExhibitionWrite, session: Annotated[Session, Depends(get_session)]) -> ExhibitionPost:
    post = ExhibitionPost()
    fill_post(post, payload)
    session.add(post)
    session.commit()
    return get_post(session, post.id)


@admin_router.put("/{post_id}", response_model=ExhibitionRead)
def update_exhibition(post_id: int, payload: ExhibitionWrite, session: Annotated[Session, Depends(get_session)]) -> ExhibitionPost:
    post = get_post(session, post_id)
    if post is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "전시 게시물을 찾을 수 없습니다.")
    post.artists.clear()
    session.flush()
    fill_post(post, payload)
    session.commit()
    return get_post(session, post.id)


@admin_router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_exhibition(post_id: int, session: Annotated[Session, Depends(get_session)]) -> None:
    post = get_post(session, post_id)
    if post is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "전시 게시물을 찾을 수 없습니다.")
    session.delete(post)
    session.commit()
