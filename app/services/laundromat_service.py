import httpx

from app.core.config import settings
from app.schemas.laundromat import LaundromatResponse

GOOGLE_PLACES_NEARBY_URL = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
GOOGLE_PLACE_DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"


async def search_nearby_laundromats(
    latitude: float,
    longitude: float,
    radius: int = 2000,
) -> list[LaundromatResponse]:
    async with httpx.AsyncClient() as client:
        response = await client.get(
            GOOGLE_PLACES_NEARBY_URL,
            params={
                "location": f"{latitude},{longitude}",
                "radius": radius,
                "type": "laundry",
                "keyword": "코인 빨래방",
                "key": settings.GOOGLE_MAPS_API_KEY,
                "language": "ko",
            },
        )
        data = response.json()
    results = []
    for place in data.get("results", []):
        loc = place.get("geometry", {}).get("location", {})
        opening = place.get("opening_hours", {})
        results.append(
            LaundromatResponse(
                place_id=place["place_id"],
                name=place["name"],
                address=place.get("vicinity", ""),
                latitude=loc.get("lat", 0),
                longitude=loc.get("lng", 0),
                is_open_now=opening.get("open_now"),
                rating=place.get("rating"),
            )
        )
    return results


async def get_laundromat_details(place_id: str) -> LaundromatResponse | None:
    async with httpx.AsyncClient() as client:
        response = await client.get(
            GOOGLE_PLACE_DETAILS_URL,
            params={
                "place_id": place_id,
                "fields": "name,formatted_address,geometry,opening_hours,rating,place_id",
                "key": settings.GOOGLE_MAPS_API_KEY,
                "language": "ko",
            },
        )
        data = response.json()
    result = data.get("result")
    if result is None:
        return None
    loc = result.get("geometry", {}).get("location", {})
    hours = result.get("opening_hours", {})
    return LaundromatResponse(
        place_id=result["place_id"],
        name=result["name"],
        address=result.get("formatted_address", ""),
        latitude=loc.get("lat", 0),
        longitude=loc.get("lng", 0),
        is_open_now=hours.get("open_now"),
        rating=result.get("rating"),
        opening_hours=hours.get("weekday_text"),
    )
