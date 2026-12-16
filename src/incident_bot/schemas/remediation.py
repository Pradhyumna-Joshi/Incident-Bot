
from enum import Enum

from pydantic import BaseModel, Field


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class RemediationPlan(BaseModel):
    incident_id: str
    root_cause: str
    actions: list[str] = Field(
        description="Recommended remediation actions"
    )
    approval_status: ApprovalStatus = ApprovalStatus.PENDING
