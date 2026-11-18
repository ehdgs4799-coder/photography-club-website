from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ScheduleEventWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: date
    title: str = Field(min_length=1, max_length=200)

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        title = value.strip()
        if not title:
            raise ValueError("제목을 입력해 주세요.")
        return title


class ScheduleEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    date: date
    title: str


class AdminLogin(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=1, max_length=1024)


class AdminSessionRead(BaseModel):
    access_token: str
    expires_at: datetime
    username: str


class AdminUserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    username: str
