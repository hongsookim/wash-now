from fastapi import FastAPI

from app.api.v1.auth import router as auth_router
from app.api.v1.laundromats import router as laundromats_router
from app.api.v1.matching import router as matching_router
from app.api.v1.orders import router as orders_router
from app.api.v1.users import router as users_router

app = FastAPI(
    title="Wash Now API",
    description="Gig economy smart laundry service",
    version="0.1.0",
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(orders_router, prefix="/api/v1")
app.include_router(matching_router, prefix="/api/v1")
app.include_router(laundromats_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {"status": "ok"}
