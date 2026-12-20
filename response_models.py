from pydantic import BaseModel, ConfigDict


class RoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class UserCreate(BaseModel):
    name: str
    role: str


class UserRegister(BaseModel):
    name: str
    password: str
    role: str


class UserResponse(BaseModel):
    id: int
    name: str
    role: RoleResponse


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"