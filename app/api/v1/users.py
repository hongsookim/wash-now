from fastapi import APIRouter, Depends, HTTPException, status
from geoalchemy2.functions import ST_MakePoint
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User, UserRole
from app.schemas.user import (
    UserLocationUpdate,
    UserResponse,
    UserStatusUpdate,
    UserUpdate,
)

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def get_my_profile(current_user: User = Depends(get_current_user)):
    return current_user


@router.patch("/me", response_model=UserResponse)
async def update_my_profile(
    update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if update.name is not None:
        current_user.name = update.name
    if update.phone is not None:
        current_user.phone = update.phone
    await db.flush()
    return current_user


@router.patch("/me/location", response_model=UserResponse)
async def update_my_location(
    update: UserLocationUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.role != UserRole.CREW:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only crew members can update location",
        )
    current_user.location = ST_MakePoint(update.longitude, update.latitude)
    await db.flush()
    return current_user


@router.patch("/me/status", response_model=UserResponse)
async def update_my_status(
    update: UserStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.role != UserRole.CREW:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only crew members can update status",
        )
    current_user.status = update.status
    await db.flush()
    return current_user
