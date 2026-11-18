import re
import uuid
import warnings
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import require_admin_session
from app.config import get_media_dir
from app.db import get_session
from app.models import ActivityPhoto, ActivityPost, ExhibitionArtist, ExhibitionPhoto, ExhibitionPost, OfficerProfile

public_router = APIRouter(tags=["photos"])
admin_router = APIRouter(
    prefix="/api/admin/photos",
    tags=["admin photos"],
    dependencies=[Depends(require_admin_session)],
)

MAX_UPLOAD_BYTES = 20 * 1024 * 1024
MAX_IMAGE_PIXELS = 25_000_000
FORMATS = {
    "JPEG": ("jpg", "image/jpeg"),
    "PNG": ("png", "image/png"),
    "WEBP": ("webp", "image/webp"),
}
CONTENT_TYPES_BY_EXTENSION = {f".{extension}": content_type for extension, content_type in FORMATS.values()}
FILENAME_PATTERN = re.compile(r"[0-9a-f]{32}\.(jpg|png|webp)\Z")


class PhotoUploadRead(BaseModel):
    src: str
    width: int
    height: int
    content_type: str
    size: int


class PhotoReferenceRead(BaseModel):
    kind: Literal["activity", "exhibition", "officer"]
    id: int
    title: str


class PhotoFileRead(BaseModel):
    filename: str
    src: str
    size: int
    modified_at: datetime
    references: list[PhotoReferenceRead]


def inspect_image(data: bytes) -> tuple[str, int, int]:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(data)) as image:
                image_format = image.format
                width, height = image.size
                if width * height > MAX_IMAGE_PIXELS:
                    raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, "사진 해상도가 너무 큽니다.")
                if image_format not in FORMATS or getattr(image, "n_frames", 1) != 1:
                    raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "JPEG, PNG, WebP 정지 이미지만 업로드할 수 있습니다.")
                image.verify()
            with Image.open(BytesIO(data)) as image:
                image.load()
        return image_format, width, height
    except (Image.DecompressionBombWarning, Image.DecompressionBombError):
        raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, "사진 해상도가 너무 큽니다.") from None
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError):
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "올바른 사진 파일이 아닙니다.") from None


def media_path(filename: str) -> Path:
    if not FILENAME_PATTERN.fullmatch(filename):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "사진을 찾을 수 없습니다.")
    return get_media_dir() / filename


@admin_router.get("", response_model=list[PhotoFileRead])
def list_photos(session: Annotated[Session, Depends(get_session)]) -> list[PhotoFileRead]:
    media_dir = get_media_dir()
    if not media_dir.exists():
        return []
    try:
        files = [(path, path.stat()) for path in media_dir.iterdir() if FILENAME_PATTERN.fullmatch(path.name) and path.is_file()]
    except OSError:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "사진 목록을 읽지 못했습니다.") from None

    references: dict[str, dict[tuple[str, int], PhotoReferenceRead]] = {}
    for src, post_id, title in session.execute(
        select(ActivityPhoto.src, ActivityPost.id, ActivityPost.title).join(ActivityPost)
    ):
        references.setdefault(src, {})[("activity", post_id)] = PhotoReferenceRead(kind="activity", id=post_id, title=title)
    for src, post_id, title in session.execute(
        select(ExhibitionPhoto.src, ExhibitionPost.id, ExhibitionPost.title)
        .join(ExhibitionArtist, ExhibitionPhoto.artist_id == ExhibitionArtist.id)
        .join(ExhibitionPost, ExhibitionArtist.post_id == ExhibitionPost.id)
    ):
        references.setdefault(src, {})[("exhibition", post_id)] = PhotoReferenceRead(kind="exhibition", id=post_id, title=title)
    for src, officer_id, name in session.execute(
        select(OfficerProfile.photo_src, OfficerProfile.id, OfficerProfile.name).where(OfficerProfile.photo_src.is_not(None))
    ):
        references.setdefault(src, {})[("officer", officer_id)] = PhotoReferenceRead(kind="officer", id=officer_id, title=name)

    files.sort(key=lambda item: item[1].st_mtime, reverse=True)
    return [
        PhotoFileRead(
            filename=path.name,
            src=f"/media/{path.name}",
            size=stat.st_size,
            modified_at=datetime.fromtimestamp(stat.st_mtime, timezone.utc),
            references=list(references.get(f"/media/{path.name}", {}).values()),
        )
        for path, stat in files
    ]


@admin_router.post("", response_model=PhotoUploadRead, status_code=status.HTTP_201_CREATED)
def upload_photo(file: Annotated[UploadFile, File()]) -> PhotoUploadRead:
    data = file.file.read(MAX_UPLOAD_BYTES + 1)
    if not data:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "사진 파일이 비어 있습니다.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, "사진은 20MB 이하로 올려 주세요.")
    image_format, width, height = inspect_image(data)
    extension, content_type = FORMATS[image_format]
    media_dir = get_media_dir()
    filename = f"{uuid.uuid4().hex}.{extension}"
    destination = media_dir / filename
    try:
        media_dir.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as saved_file:
            saved_file.write(data)
    except OSError:
        try:
            destination.unlink(missing_ok=True)
        except OSError:
            pass
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "사진을 저장하지 못했습니다.") from None
    return PhotoUploadRead(src=f"/media/{filename}", width=width, height=height, content_type=content_type, size=len(data))


@public_router.get("/media/{filename}")
def get_photo(filename: str) -> FileResponse:
    path = media_path(filename)
    if not path.is_file():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "사진을 찾을 수 없습니다.")
    content_type = CONTENT_TYPES_BY_EXTENSION[path.suffix]
    return FileResponse(path, media_type=content_type, headers={"X-Content-Type-Options": "nosniff"})


@admin_router.delete("/{filename}", status_code=status.HTTP_204_NO_CONTENT)
def delete_photo(filename: str, session: Annotated[Session, Depends(get_session)]) -> None:
    path = media_path(filename)
    if not path.is_file():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "사진을 찾을 수 없습니다.")
    source = f"/media/{filename}"
    if session.scalar(select(ExhibitionPhoto.id).where(ExhibitionPhoto.src == source).limit(1)) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "전시 게시물에서 사용 중인 사진입니다.")
    if session.scalar(select(ActivityPhoto.id).where(ActivityPhoto.src == source).limit(1)) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "활동 기록에서 사용 중인 사진입니다.")
    if session.scalar(select(OfficerProfile.id).where(OfficerProfile.photo_src == source).limit(1)) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "운영진 소개에서 사용 중인 사진입니다.")
    try:
        path.unlink()
    except OSError:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "사진을 삭제하지 못했습니다.") from None
