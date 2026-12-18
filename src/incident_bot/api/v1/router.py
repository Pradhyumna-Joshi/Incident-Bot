from fastapi import APIRouter

from incident_bot.api.v1.routers import incidents
from incident_bot.api.v1.routers import investigations

api_router = APIRouter()

api_router.include_router(
    incidents.router, prefix="/incidents", tags=["Incidents"])

api_router.include_router(
    investigations.router, prefix="/investigations", tags=["Investigations"])
