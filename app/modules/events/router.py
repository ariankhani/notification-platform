
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlmodel.ext.asyncio.session import AsyncSession

from app.db.dependencies import get_session

from . import service
from .schemas import EventCreate, EventResponse, EventUpdate

SessionDep = Annotated[AsyncSession, Depends(get_session)]

router = APIRouter(
    prefix="/events",
    tags=["Events"],
)


@router.post(
    "/",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_event(
    session: SessionDep,
    data: EventCreate,
) -> EventResponse:
    return await service.create_event(session, data)


@router.get(
    "/",
    response_model=list[EventResponse],
)
async def list_events(
    session: SessionDep,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> list[EventResponse]:
    return await service.list_events(session, skip, limit)


@router.get(
    "/{event_id}",
    response_model=EventResponse,
)
async def get_event(
    session: SessionDep,
    event_id: int,
) -> EventResponse:
    try:
        return await service.get_event(session, event_id)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.patch(
    "/{event_id}",
    response_model=EventResponse,
)
async def update_event(
    session: SessionDep,
    event_id: int,
    data: EventUpdate,
) -> EventResponse:
    try:
        return await service.update_event(
            session, event_id, data
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_event(
    session: SessionDep,
    event_id: int,
) -> Response:
    deleted = await service.delete_event(session, event_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
