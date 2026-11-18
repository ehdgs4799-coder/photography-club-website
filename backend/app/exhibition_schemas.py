from datetime import datetime
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel


class ExhibitionPhotoWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    src: str = Field(min_length=1, max_length=2048)
    alt: str = Field(min_length=1, max_length=300)

    @field_validator("src")
    @classmethod
    def valid_source(cls, value: str) -> str:
        source = value.strip()
        if source.startswith(("/gallery/", "/media/")) and ".." not in source and "\\" not in source:
            return source
        parsed = urlsplit(source)
        if parsed.scheme == "https" and parsed.hostname and not parsed.username and not parsed.password:
            return source
        raise ValueError("사진 주소는 /gallery/, /media/ 경로 또는 HTTPS 주소여야 합니다.")

    @field_validator("alt")
    @classmethod
    def nonblank_alt(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("사진 설명을 입력해 주세요.")
        return cleaned


class ExhibitionArtistWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cohort: str = Field(min_length=1, max_length=100)
    artist: str = Field(min_length=1, max_length=100)
    title: str = Field(min_length=1, max_length=200)
    photos: list[ExhibitionPhotoWrite] = Field(min_length=1)

    @field_validator("cohort", "artist", "title")
    @classmethod
    def nonblank_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("값을 입력해 주세요.")
        return cleaned


class ExhibitionWrite(BaseModel):
    model_config = ConfigDict(extra="forbid", alias_generator=to_camel, populate_by_name=True)

    title: str = Field(min_length=1, max_length=200)
    published_at: datetime
    summary: str | None = Field(default=None, max_length=3000)
    period: str | None = Field(default=None, max_length=200)
    venue: str | None = Field(default=None, max_length=200)
    is_published: bool = False
    artists: list[ExhibitionArtistWrite] = Field(min_length=1)

    @field_validator("title")
    @classmethod
    def nonblank_title(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("전시 제목을 입력해 주세요.")
        return cleaned

    @field_validator("published_at")
    @classmethod
    def timezone_required(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("게시 시각에는 시간대가 필요합니다.")
        return value


class ExhibitionPhotoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    src: str
    alt: str


class ExhibitionArtistRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cohort: str
    artist: str
    title: str
    photos: list[ExhibitionPhotoRead]


class ExhibitionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True, alias_generator=to_camel, populate_by_name=True)

    id: int
    kind: Literal["exhibition"] = "exhibition"
    title: str
    published_at: datetime
    summary: str | None
    period: str | None
    venue: str | None
    is_published: bool
    artists: list[ExhibitionArtistRead]
