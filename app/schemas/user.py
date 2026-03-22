import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.user import UserRole, UserStatus


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    name: str
    phone: str | None = None
    role: UserRole
    status: UserStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None


class UserLocationUpdate(BaseModel):
    latitude: float
    longitude: float


class UserStatusUpdate(BaseModel):
    status: UserStatus
