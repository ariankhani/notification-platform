from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from .models import Role, UserRole
from .schemas import (
    RoleCreate,
    RoleResponse,
    RoleUpdate,
    UserRoleAssign,
    UserRoleResponse,
)


async def create_role(session: AsyncSession, data: RoleCreate) -> RoleResponse:
    stmt = select(Role).where(Role.name == data.name)
    result = await session.exec(stmt)
    if result.first():
        raise ValueError("Role with this name already exists")

    role = Role(**data.model_dump())
    session.add(role)
    await session.commit()
    await session.refresh(role)
    return RoleResponse.model_validate(role)


async def list_roles(session: AsyncSession) -> list[RoleResponse]:
    stmt = select(Role)
    result = await session.exec(stmt)
    return [RoleResponse.model_validate(r) for r in result.all()]


async def get_role(session: AsyncSession, role_id: int) -> RoleResponse:
    stmt = select(Role).where(Role.id == role_id)
    result = await session.exec(stmt)
    role = result.first()
    if not role:
        raise ValueError("Role not found")
    return RoleResponse.model_validate(role)


async def update_role(
    session: AsyncSession, role_id: int, data: RoleUpdate
) -> RoleResponse:
    stmt = select(Role).where(Role.id == role_id)
    result = await session.exec(stmt)
    role = result.first()
    if not role:
        raise ValueError("Role not found")

    if data.name and data.name != role.name:
        duplicate = select(Role).where(Role.name == data.name)
        dup_result = await session.exec(duplicate)
        if dup_result.first():
            raise ValueError("Another role with this name already exists")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(role, field, value)

    session.add(role)
    await session.commit()
    await session.refresh(role)
    return RoleResponse.model_validate(role)


async def delete_role(session: AsyncSession, role_id: int) -> bool:
    stmt = select(Role).where(Role.id == role_id)
    result = await session.exec(stmt)
    role = result.first()
    if not role:
        return False

    await session.delete(role)
    await session.commit()
    return True


async def assign_role_to_user(
    session: AsyncSession, data: UserRoleAssign
) -> UserRoleResponse:
    stmt = select(UserRole).where(
        UserRole.user_id == data.user_id,
        UserRole.role_id == data.role_id,
    )
    result = await session.exec(stmt)
    if result.first():
        raise ValueError("This role is already assigned to the user")

    user_role = UserRole(user_id=data.user_id, role_id=data.role_id)
    session.add(user_role)
    await session.commit()
    await session.refresh(user_role)

    role_stmt = select(Role).where(Role.id == data.role_id)
    role_result = await session.exec(role_stmt)
    role = role_result.first()

    return UserRoleResponse(
        user_id=user_role.user_id,
        role_id=user_role.role_id,
        role_name=role.name if role else None,
    )


async def get_user_roles(session: AsyncSession, user_id: int) -> list[UserRoleResponse]:
    stmt = (
        select(UserRole, Role.name)
        .join(Role, UserRole.role_id == Role.id)
        .where(UserRole.user_id == user_id)
    )
    result = await session.exec(stmt)
    return [
        UserRoleResponse(user_id=ur.user_id, role_id=ur.role_id, role_name=role_name)
        for ur, role_name in result.all()
    ]


async def remove_role_from_user(session: AsyncSession, user_id: int, role_id: int) -> bool:
    stmt = select(UserRole).where(
        UserRole.user_id == user_id,
        UserRole.role_id == role_id,
    )
    result = await session.exec(stmt)
    user_role = result.first()
    if not user_role:
        return False

    await session.delete(user_role)
    await session.commit()
    return True