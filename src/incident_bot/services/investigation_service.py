
from sqlalchemy import select
from sqlalchemy.orm import Session

from incident_bot.db.models import Investigation


class InvestigationService:

    @staticmethod
    def create(db: Session, thread_id: str, description: str):
        investigation = Investigation(
            thread_id=thread_id,
            incident_description=description,
            status="investigating",
        )

        db.add(investigation)
        db.commit()
        db.refresh(investigation)

        return investigation

    @staticmethod
    def update(db: Session, thread_id: str, **kwargs):
        investigation = db.get(Investigation, thread_id)

        if investigation is None:
            return None

        for key, value in kwargs.items():
            setattr(investigation, key, value)

        db.commit()
        db.refresh(investigation)

        return investigation

    @staticmethod
    def get_by_id(db: Session, thread_id: str):
        return db.get(Investigation, thread_id)

    @staticmethod
    def get_all(db: Session):
        statement = select(Investigation).order_by(
            Investigation.created_at.desc()
        )
        return list(db.scalars(statement).all())
