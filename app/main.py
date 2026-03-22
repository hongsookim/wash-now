from fastapi import FastAPI

app = FastAPI(
    title="Wash Now API",
    description="Gig economy smart laundry service",
    version="0.1.0",
)


@app.get("/health")
async def health_check():
    return {"status": "ok"}
