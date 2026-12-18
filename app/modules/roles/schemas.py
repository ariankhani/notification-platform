from pydantic import BaseModel, Field


class RoleBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    description: str | None = Field(None, max_length=200)


class RoleCreate(RoleBase):
    pass


class RoleUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=50)
    description: str | None = Field(None, max_length=200)


class RoleResponse(RoleBase):
    id: int

    model_config = {"from_attributes": True}


class UserRoleAssign(BaseModel):
    user_id: int = Field(..., gt=0)
    role_id: int = Field(..., gt=0)


class UserRoleResponse(BaseModel):
    user_id: int
    role_id: int
    role_name: str | None = None

    model_config = {"from_attributes": True}