
from datetime import datetime

from sqlalchemy import DateTime, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from incident_bot.db.base import Base


class Investigation(Base):
    __tablename__ = "investigations"

    thread_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    incident_description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="investigating",
    )

    report: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )

    remediation_plan: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
