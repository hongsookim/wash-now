from pydantic import BaseModel


class LaundromatResponse(BaseModel):
    place_id: str
    name: str
    address: str
    latitude: float
    longitude: float
    is_open_now: bool | None = None
    rating: float | None = None
    opening_hours: list[str] | None = None
    distance_meters: float | None = None


class NearbyRequest(BaseModel):
    latitude: float
    longitude: float
    radius: int = 2000  # meters


class RouteResponse(BaseModel):
    pickup_to_laundromat_minutes: float | None = None
    laundromat_to_delivery_minutes: float | None = None
    total_minutes: float | None = None
    recommended_laundromat: LaundromatResponse | None = None
