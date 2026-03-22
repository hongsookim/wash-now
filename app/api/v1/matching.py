import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.order import OrderStatus
from app.models.user import User, UserRole
from app.schemas.order import OrderResponse
from app.services.matching_service import accept_order, find_nearby_crews
from app.services.order_service import get_order_by_id, update_order_status

router = APIRouter(prefix="/matching", tags=["matching"])


@router.post("/request", response_model=OrderResponse)
async def request_matching(
    order_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    order = await get_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
        )
    if order.customer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the order owner can request matching",
        )
    try:
        order = await update_order_status(db, order, OrderStatus.MATCHING)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return order


@router.post("/accept/{order_id}", response_model=OrderResponse)
async def accept_matching(
    order_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.role != UserRole.CREW:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only crew members can accept orders",
        )
    try:
        order = await accept_order(db, order_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return order


@router.post("/reject/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
async def reject_matching(
    order_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.role != UserRole.CREW:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only crew members can reject orders",
        )
