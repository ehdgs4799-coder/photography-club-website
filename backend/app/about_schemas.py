from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel


class AboutActivityWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=3000)

    @field_validator("title", "description")
    @classmethod
    def nonblank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("제목과 설명을 입력해 주세요.")
        return cleaned


class OfficerWrite(BaseModel):
    model_config = ConfigDict(extra="forbid", alias_generator=to_camel, populate_by_name=True)

    name: str = Field(min_length=1, max_length=100)
    role: str = Field(min_length=1, max_length=100)
    term: str = Field(min_length=1, max_length=100)
    introduction: str = Field(min_length=1, max_length=3000)
    photo_src: str | None = Field(default=None, max_length=2048, pattern=r"^/media/[0-9a-f]{32}\.(jpg|png|webp)$")

    @field_validator("name", "role", "term", "introduction")
    @classmethod
    def nonblank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("운영진 정보를 모두 입력해 주세요.")
        return cleaned


class AboutActivitiesWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: list[AboutActivityWrite] = Field(max_length=30)


class OfficersWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: list[OfficerWrite] = Field(max_length=100)


class AboutActivityRead(AboutActivityWrite):
    model_config = ConfigDict(from_attributes=True)

    id: int
    position: int


class OfficerRead(OfficerWrite):
    model_config = ConfigDict(from_attributes=True, alias_generator=to_camel, populate_by_name=True)

    id: int
    position: int
