
from pydantic import BaseModel
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class Confidence(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Evidence(BaseModel):
    source: str = Field(
        description="Where the evidence came from: logs, metrics, or runbook"
    )
    observation: str = Field(
        description="The specific observation found during investigation"
    )
    supports_hypothesis: bool = Field(
        description="Whether this observation supports the proposed root cause"
    )


class InvestigationReport(BaseModel):
    summary: str = Field(description="Short incident investigation summary")

    observed_symptoms: list[str] = Field(
        description="Symptoms identified during investigation"
    )

    root_cause: str = Field(
        description="Most likely root cause, or state that it remains unknown"
    )

    confidence: Confidence

    evidence: list[Evidence]

    recommended_actions: list[str] = Field(
        description="Troubleshooting and remediation recommendations"
    )

    unresolved_questions: list[str] = Field(
        default_factory=list,
        description="Questions that require further investigation"
    )


class InvestigationRequest(BaseModel):
    incident: str = Field(
        min_length=20,
        description="Description of the incident to investigate",
    )


class InvestigationSummary(BaseModel):
    thread_id: str
    incident_description: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class InvestigationDetail(InvestigationSummary):
    report: dict | None = None
    remediation_plan: dict | None = None
