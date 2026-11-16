from datetime import date

from pydantic import BaseModel, ConfigDict


class ScheduleEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    date: date
    title: str
