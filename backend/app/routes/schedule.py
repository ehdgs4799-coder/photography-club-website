from calendar import monthrange
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import ScheduleEvent
from app.schemas import ScheduleEventRead

router = APIRouter(prefix="/api/schedule", tags=["schedule"])


@router.get("", response_model=list[ScheduleEventRead])
def get_monthly_schedule(
    year: Annotated[int, Query(ge=1, le=9999)],
    month: Annotated[int, Query(ge=1, le=12)],
    session: Annotated[Session, Depends(get_session)],
) -> list[ScheduleEvent]:
    first_day = date(year, month, 1)
    last_day = date(year, month, monthrange(year, month)[1])
    statement = (
        select(ScheduleEvent)
        .where(ScheduleEvent.date >= first_day, ScheduleEvent.date <= last_day)
        .order_by(ScheduleEvent.date, ScheduleEvent.id)
    )
    return list(session.scalars(statement))
