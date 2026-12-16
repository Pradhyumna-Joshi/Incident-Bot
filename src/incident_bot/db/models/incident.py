import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum as SQLAlchemyEnum
from sqlalchemy import String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from incident_bot.db.base import Base
from incident_bot.schemas.incident import (
    Severity,
    Environment,
    IncidentStatus,
)


class Incident(Base):
    __tablename__ = "incidents"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    title: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    service_name: Mapped[str] = mapped_column(String(100), nullable=False)

    severity: Mapped[Severity] = mapped_column(
        SQLAlchemyEnum(Severity, name="incident_severity"),
        nullable=False,
    )

    environment: Mapped[Environment] = mapped_column(
        SQLAlchemyEnum(Environment, name="incident_environment"),
        nullable=False,
    )

    status: Mapped[IncidentStatus] = mapped_column(
        SQLAlchemyEnum(IncidentStatus, name="incident_status"),
        nullable=False,
        default=IncidentStatus.SUBMITTED,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
