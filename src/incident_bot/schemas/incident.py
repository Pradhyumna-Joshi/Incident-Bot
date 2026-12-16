from enum import Enum
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict


class Severity(str, Enum):
    SEV1 = "SEV1"
    SEV2 = "SEV2"
    SEV3 = "SEV3"
    SEV4 = "SEV4"


class IncidentStatus(str, Enum):
    SUBMITTED = "submitted"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"


class Environment(str, Enum):
    PROD = "production"
    STAGING = "staging"
    DEV = "development"


class IncidentCreate(BaseModel):
    title: str = Field(min_length=5, max_length=120)
    description: str = Field(min_length=20)
    service_name: str
    severity: Severity
    environment: Environment


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str
    service_name: str
    severity: Severity
    environment: Environment
    status: IncidentStatus
    created_at: datetime
