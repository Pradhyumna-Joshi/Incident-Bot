from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from incident_bot.db.models import Incident
from incident_bot.schemas.incident import IncidentCreate


class IncidentService:

    @staticmethod
    def get_all(db: Session) -> list[Incident]:
        statement = select(Incident).order_by(Incident.created_at.desc())
        return list(db.scalars(statement).all())

    @staticmethod
    def get_by_id(db: Session, incident_id: UUID) -> Incident | None:
        return db.get(Incident, incident_id)

    @staticmethod
    def create(db: Session, data: IncidentCreate) -> Incident:
        incident = Incident(**data.model_dump())

        db.add(incident)
        db.commit()
        db.refresh(incident)

        return incident
