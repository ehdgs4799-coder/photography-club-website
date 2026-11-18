from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel

from app.exhibition_schemas import ExhibitionPhotoRead, ExhibitionPhotoWrite


class ActivityWrite(BaseModel):
    model_config = ConfigDict(extra="forbid", alias_generator=to_camel, populate_by_name=True)

    title: str = Field(min_length=1, max_length=200)
    published_at: datetime
    summary: str | None = Field(default=None, max_length=3000)
    is_published: bool = False
    photos: list[ExhibitionPhotoWrite] = Field(min_length=1)

    @field_validator("title")
    @classmethod
    def nonblank_title(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("활동 제목을 입력해 주세요.")
        return cleaned

    @field_validator("published_at")
    @classmethod
    def timezone_required(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("게시 시각에는 시간대가 필요합니다.")
        return value


class ActivityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True, alias_generator=to_camel, populate_by_name=True)

    id: int
    kind: Literal["activity"] = "activity"
    title: str
    published_at: datetime
    summary: str | None
    is_published: bool
    photos: list[ExhibitionPhotoRead]
