from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.laundromat import LaundromatResponse
from app.services.laundromat_service import (
    get_laundromat_details,
    search_nearby_laundromats,
)

router = APIRouter(prefix="/laundromats", tags=["laundromats"])


@router.get("/nearby", response_model=list[LaundromatResponse])
async def get_nearby_laundromats(
    lat: float = Query(..., description="Latitude"),
    lng: float = Query(..., description="Longitude"),
    radius: int = Query(2000, description="Search radius in meters"),
    current_user: User = Depends(get_current_user),
):
    return await search_nearby_laundromats(lat, lng, radius)


@router.get("/{place_id}", response_model=LaundromatResponse)
async def get_laundromat_detail(
    place_id: str,
    current_user: User = Depends(get_current_user),
):
    result = await get_laundromat_details(place_id)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Laundromat not found",
        )
    return result
