import uuid

from geoalchemy2.functions import ST_DWithin, ST_Distance, ST_MakePoint
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order, OrderStatus
from app.models.user import User, UserRole, UserStatus


async def find_nearby_crews(
    db: AsyncSession,
    pickup_lat: float,
    pickup_lng: float,
    radius_meters: int = 2000,
) -> list[User]:
    pickup_point = ST_MakePoint(pickup_lng, pickup_lat)
    stmt = (
        select(User)
        .where(
            User.role == UserRole.CREW,
            User.status == UserStatus.ACTIVE,
            User.location.isnot(None),
            ST_DWithin(User.location, pickup_point, radius_meters),
        )
        .order_by(ST_Distance(User.location, pickup_point))
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def accept_order(
    db: AsyncSession,
    order_id: uuid.UUID,
    crew_id: uuid.UUID,
) -> Order:
    stmt = select(Order).where(
        Order.id == order_id,
        Order.status == OrderStatus.MATCHING,
    )
    result = await db.execute(stmt)
    order = result.scalar_one_or_none()
    if order is None:
        raise ValueError("Order not found or not in matching status")
    order.crew_id = crew_id
    order.status = OrderStatus.PICKED_UP
    await db.flush()
    return order


async def reject_order(
    db: AsyncSession,
    order_id: uuid.UUID,
    crew_id: uuid.UUID,
) -> None:
    pass
