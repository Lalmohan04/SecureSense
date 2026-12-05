from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apps.api.routes.encrypted_sensor import router as encrypted_sensor_router
from apps.api.routes.health import router as health_router
from apps.api.routes.v1 import router as v1_router
from securesense.config import get_settings

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="SecureSense research prototype API. Not production hardened.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)
app.include_router(health_router)
app.include_router(v1_router, prefix="/api/v1")
app.include_router(encrypted_sensor_router, prefix="/api/v1")

@app.get("/")
def root() -> dict[str, str]:
    return {"name": settings.app_name, "docs": "/docs", "health": "/health"}
