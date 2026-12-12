from uuid import UUID
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.incident import IncidentCreate, IncidentResponse, IncidentStatus

router = APIRouter()

database = []


def get_database():
    return database


@router.get("/", response_model=list[IncidentResponse], status_code=status.HTTP_200_OK)
def get_incidents(db=Depends(get_database)):
    return db


@router.get("/{incident_id}")
def get_incident_by_id(incident_id: UUID, response_model=IncidentResponse, db=Depends(get_database)):
    incident = next((inc for inc in db if inc["id"] == incident_id), None)
    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")
    return incident


@router.post("/", response_model=IncidentResponse, status_code=status.HTTP_201_CREATED)
def create_incident(incident: IncidentCreate, db=Depends(get_database)):
    new_incident = {**incident.model_dump(), "id": uuid.uuid4(),
                    "status": IncidentStatus.SUBMITTED, "created_at": datetime.now(timezone.utc)}
    db.append(new_incident)
    return new_incident
