import enum
import uuid

from geoalchemy2 import Geography
from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class OrderStatus(str, enum.Enum):
    ORDERED = "ordered"
    MATCHING = "matching"
    PICKED_UP = "picked_up"
    WASHING = "washing"
    DELIVERING = "delivering"
    DELIVERED = "delivered"
    CANCELED = "canceled"


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    customer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    crew_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus), default=OrderStatus.ORDERED
    )
    pickup_address: Mapped[str] = mapped_column(String(500))
    pickup_location = mapped_column(
        Geography(geometry_type="POINT", srid=4326), nullable=False
    )
    delivery_address: Mapped[str] = mapped_column(String(500))
    delivery_location = mapped_column(
        Geography(geometry_type="POINT", srid=4326), nullable=False
    )
    memo: Mapped[str | None] = mapped_column(Text, nullable=True)
    estimated_at: Mapped[str | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[str] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[str] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    customer = relationship(
        "User", back_populates="customer_orders", foreign_keys=[customer_id]
    )
    crew = relationship("User", back_populates="crew_orders", foreign_keys=[crew_id])
    logs = relationship("OrderLog", back_populates="order", cascade="all, delete-orphan")
