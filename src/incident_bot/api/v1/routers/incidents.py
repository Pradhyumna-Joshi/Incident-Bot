from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from incident_bot.db.session import get_db
from incident_bot.schemas.incident import IncidentCreate, IncidentResponse
from incident_bot.services.incident_service import IncidentService


router = APIRouter()


@router.get(
    "/",
    response_model=list[IncidentResponse],
    status_code=status.HTTP_200_OK,
)
def get_incidents(db: Session = Depends(get_db)):
    return IncidentService.get_all(db)


@router.get(
    "/{incident_id}",
    response_model=IncidentResponse,
    status_code=status.HTTP_200_OK,
)
def get_incident_by_id(incident_id: UUID, db: Session = Depends(get_db)):
    incident = IncidentService.get_by_id(db, incident_id)

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found",
        )

    return incident


@router.post(
    "/",
    response_model=IncidentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_incident(
    incident: IncidentCreate,
    db: Session = Depends(get_db),
):
    return IncidentService.create(db, incident)
