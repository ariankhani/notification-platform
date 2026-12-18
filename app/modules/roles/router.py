from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from app.db.dependencies import get_session

from . import services
from .schemas import (
    RoleCreate,
    RoleResponse,
    RoleUpdate,
    UserRoleAssign,
    UserRoleResponse,
)

router = APIRouter(prefix="/roles", tags=["Roles"])

# ✅ تعریف Dependency به صورت ماژولار (رفع خطای B008 و تمیزتر شدن کد)
SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.post("/", response_model=RoleResponse, status_code=201)
async def create_role(data: RoleCreate, session: SessionDep):
    try:
        return await services.create_role(session, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=list[RoleResponse])
async def list_roles(session: SessionDep):
    return await services.list_roles(session)


@router.get("/{role_id}", response_model=RoleResponse)
async def get_role(role_id: int, session: SessionDep):
    try:
        return await services.get_role(session, role_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch("/{role_id}", response_model=RoleResponse)
async def update_role(role_id: int, data: RoleUpdate, session: SessionDep):
    try:
        return await services.update_role(session, role_id, data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{role_id}", status_code=204)
async def delete_role(role_id: int, session: SessionDep):
    deleted = await services.delete_role(session, role_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Role not found")


@router.post("/assign", response_model=UserRoleResponse, status_code=201)
async def assign_role(data: UserRoleAssign, session: SessionDep):
    try:
        return await services.assign_role_to_user(session, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/users/{user_id}/roles", response_model=list[UserRoleResponse])
async def get_user_roles(user_id: int, session: SessionDep):
    return await services.get_user_roles(session, user_id)


@router.delete("/users/{user_id}/roles/{role_id}", status_code=204)
async def remove_role_from_user(user_id: int, role_id: int, session: SessionDep):
    removed = await services.remove_role_from_user(session, user_id, role_id)
    if not removed:
        raise HTTPException(status_code=404, detail="Role assignment not found")