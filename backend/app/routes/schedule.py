from calendar import monthrange
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import require_admin_session
from app.db import get_session
from app.models import AdminSession, ScheduleEvent
from app.schemas import ScheduleEventRead, ScheduleEventWrite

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


@router.post("", response_model=ScheduleEventRead, status_code=status.HTTP_201_CREATED)
def create_schedule_event(
    payload: ScheduleEventWrite,
    session: Annotated[Session, Depends(get_session)],
    _: Annotated[AdminSession, Depends(require_admin_session)],
) -> ScheduleEvent:
    event = ScheduleEvent(date=payload.date, title=payload.title)
    session.add(event)
    session.commit()
    session.refresh(event)
    return event


@router.put("/{event_id}", response_model=ScheduleEventRead)
def update_schedule_event(
    event_id: int,
    payload: ScheduleEventWrite,
    session: Annotated[Session, Depends(get_session)],
    _: Annotated[AdminSession, Depends(require_admin_session)],
) -> ScheduleEvent:
    event = session.get(ScheduleEvent, event_id)
    if event is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "일정을 찾을 수 없습니다.")
    event.date = payload.date
    event.title = payload.title
    session.commit()
    session.refresh(event)
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_schedule_event(
    event_id: int,
    session: Annotated[Session, Depends(get_session)],
    _: Annotated[AdminSession, Depends(require_admin_session)],
) -> None:
    event = session.get(ScheduleEvent, event_id)
    if event is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "일정을 찾을 수 없습니다.")
    session.delete(event)
    session.commit()
