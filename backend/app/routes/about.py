from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.about_schemas import (
    AboutActivitiesWrite,
    AboutActivityRead,
    OfficerRead,
    OfficersWrite,
)
from app.auth import require_admin_session
from app.db import get_session
from app.models import AboutActivity, OfficerProfile

public_router = APIRouter(prefix="/api/about", tags=["about"])
admin_router = APIRouter(
    prefix="/api/admin/about",
    tags=["admin about"],
    dependencies=[Depends(require_admin_session)],
)


def activities(session: Session) -> list[AboutActivity]:
    return list(session.scalars(select(AboutActivity).order_by(AboutActivity.position, AboutActivity.id)))


def officers(session: Session) -> list[OfficerProfile]:
    return list(session.scalars(select(OfficerProfile).order_by(OfficerProfile.position, OfficerProfile.id)))


@public_router.get("/activities", response_model=list[AboutActivityRead])
def list_about_activities(session: Annotated[Session, Depends(get_session)]) -> list[AboutActivity]:
    return activities(session)


@public_router.get("/officers", response_model=list[OfficerRead])
def list_officers(session: Annotated[Session, Depends(get_session)]) -> list[OfficerProfile]:
    return officers(session)


@admin_router.put("/activities", response_model=list[AboutActivityRead])
def save_about_activities(
    payload: AboutActivitiesWrite, session: Annotated[Session, Depends(get_session)]
) -> list[AboutActivity]:
    session.execute(delete(AboutActivity))
    session.add_all(
        AboutActivity(position=index, title=item.title, description=item.description)
        for index, item in enumerate(payload.items)
    )
    session.commit()
    return activities(session)


@admin_router.put("/officers", response_model=list[OfficerRead])
def save_officers(payload: OfficersWrite, session: Annotated[Session, Depends(get_session)]) -> list[OfficerProfile]:
    session.execute(delete(OfficerProfile))
    session.add_all(
        OfficerProfile(
            position=index,
            name=item.name,
            role=item.role,
            term=item.term,
            introduction=item.introduction,
            photo_src=item.photo_src,
        )
        for index, item in enumerate(payload.items)
    )
    session.commit()
    return officers(session)
