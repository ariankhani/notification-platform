from typing import Annotated

from fastapi import Query
from sqlmodel import col, select
from sqlmodel.ext.asyncio.session import AsyncSession

from .models import Event
from .schemas import EventCreate, EventResponse, EventUpdate

skip: Annotated[int, Query(ge=0)] = 0
limit: Annotated[int, Query(ge=1, le=100)] = 50

async def create_event(session: AsyncSession, data: EventCreate) -> EventResponse:
    event = Event(**data.model_dump())
    session.add(event)
    await session.commit()
    await session.refresh(event)
    return EventResponse.model_validate(event)


async def list_events(
    session: AsyncSession, skip: int = 0, limit: int = 50
) -> list[EventResponse]:
    stmt = select(Event).order_by(col(Event.id).desc()).offset(skip).limit(limit)
    result = await session.exec(stmt)
    return [EventResponse.model_validate(e) for e in result.all()]


async def get_event(session: AsyncSession, event_id: int) -> EventResponse:
    event = await session.get(Event, event_id)
    if not event:
        raise ValueError("Event not found")
    return EventResponse.model_validate(event)


async def update_event(
    session: AsyncSession, event_id: int, data: EventUpdate
) -> EventResponse:
    event = await session.get(Event, event_id)
    if not event:
        raise ValueError("Event not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(event, field, value)

    session.add(event)
    await session.commit()
    await session.refresh(event)
    return EventResponse.model_validate(event)


async def delete_event(session: AsyncSession, event_id: int) -> bool:
    event = await session.get(Event, event_id)
    if not event:
        return False

    await session.delete(event)
    await session.commit()
    return True