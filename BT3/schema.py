from pydantic import BaseModel
class LoginRequest(BaseModel):
    username: str
    password: str
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
class UserResponse(BaseModel):
    username: str
    role: str
    is_active: bool
class ResourceCreate(BaseModel):
    title: str
    description: str
    url: str
    is_published: bool = False


class ResourcePublishUpdate(BaseModel):
    is_published: bool


class ResourceResponse(BaseModel):
    id: int
    title: str
    description: str
    url: str
    is_published: bool
    created_by: str