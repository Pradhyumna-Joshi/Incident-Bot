from fastapi import APIRouter

from app.api.v1.routers import incidents


api_router = APIRouter()

api_router.include_router(
    incidents.router, prefix="/incidents", tags=["incidents"])
