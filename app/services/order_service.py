import uuid

from geoalchemy2.functions import ST_MakePoint
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.log import OrderLog
from app.models.order import Order, OrderStatus

VALID_TRANSITIONS: dict[OrderStatus, list[OrderStatus]] = {
    OrderStatus.ORDERED: [OrderStatus.MATCHING, OrderStatus.CANCELED],
    OrderStatus.MATCHING: [OrderStatus.PICKED_UP, OrderStatus.CANCELED],
    OrderStatus.PICKED_UP: [OrderStatus.WASHING, OrderStatus.CANCELED],
    OrderStatus.WASHING: [OrderStatus.DELIVERING],
    OrderStatus.DELIVERING: [OrderStatus.DELIVERED],
    OrderStatus.DELIVERED: [],
    OrderStatus.CANCELED: [],
}


async def create_order(
    db: AsyncSession,
    customer_id: uuid.UUID,
    pickup_address: str,
    pickup_lat: float,
    pickup_lng: float,
    delivery_address: str,
    delivery_lat: float,
    delivery_lng: float,
    memo: str | None = None,
) -> Order:
    order = Order(
        customer_id=customer_id,
        status=OrderStatus.ORDERED,
        pickup_address=pickup_address,
        pickup_location=ST_MakePoint(pickup_lng, pickup_lat),
        delivery_address=delivery_address,
        delivery_location=ST_MakePoint(delivery_lng, delivery_lat),
        memo=memo,
    )
    db.add(order)
    await db.flush()
    return order


async def get_user_orders(
    db: AsyncSession, user_id: uuid.UUID, role: str
) -> list[Order]:
    if role == "customer":
        stmt = select(Order).where(Order.customer_id == user_id)
    else:
        stmt = select(Order).where(Order.crew_id == user_id)
    stmt = stmt.order_by(Order.created_at.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_order_by_id(db: AsyncSession, order_id: uuid.UUID) -> Order | None:
    stmt = (
        select(Order)
        .where(Order.id == order_id)
        .options(selectinload(Order.logs))
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def update_order_status(
    db: AsyncSession,
    order: Order,
    new_status: OrderStatus,
) -> Order:
    allowed = VALID_TRANSITIONS.get(order.status, [])
    if new_status not in allowed:
        raise ValueError(
            f"Cannot transition from {order.status.value} to {new_status.value}"
        )
    order.status = new_status
    log = OrderLog(order_id=order.id, status=new_status.value)
    db.add(log)
    await db.flush()
    return order


async def add_order_log(
    db: AsyncSession,
    order_id: uuid.UUID,
    status: str,
    photo_url: str | None = None,
    note: str | None = None,
) -> OrderLog:
    log = OrderLog(
        order_id=order_id,
        status=status,
        photo_url=photo_url,
        note=note,
    )
    db.add(log)
    await db.flush()
    return log
