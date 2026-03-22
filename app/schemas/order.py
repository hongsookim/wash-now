import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.order import OrderStatus


class OrderCreate(BaseModel):
    pickup_address: str
    pickup_latitude: float
    pickup_longitude: float
    delivery_address: str
    delivery_latitude: float
    delivery_longitude: float
    memo: str | None = None


class OrderResponse(BaseModel):
    id: uuid.UUID
    customer_id: uuid.UUID
    crew_id: uuid.UUID | None = None
    status: OrderStatus
    pickup_address: str
    delivery_address: str
    memo: str | None = None
    estimated_at: datetime | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class OrderLogCreate(BaseModel):
    photo_url: str | None = None
    note: str | None = None


class OrderLogResponse(BaseModel):
    id: uuid.UUID
    order_id: uuid.UUID
    status: str
    photo_url: str | None = None
    note: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
