
from langgraph.types import interrupt, Command

from incident_bot.schemas.remediation import (
    ApprovalStatus,
    RemediationPlan,
)


def request_approval(state):
    report = state["report"]

    plan = RemediationPlan(
        incident_id=state["incident_id"],
        root_cause=report.root_cause,
        actions=report.recommended_actions,
    )

    decision = interrupt(plan.model_dump())

    if decision.get("approved"):
        plan.approval_status = ApprovalStatus.APPROVED
    else:
        plan.approval_status = ApprovalStatus.REJECTED

    return {"remediation_plan": plan}
