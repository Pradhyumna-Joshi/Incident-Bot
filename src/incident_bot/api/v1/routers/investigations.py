
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, status
from langchain_core.messages import HumanMessage
from langgraph.types import Command
from sqlalchemy.orm import Session

from incident_bot.db.session import get_db
from incident_bot.schemas.approval import ApprovalRequest
from incident_bot.schemas.investigation import InvestigationRequest
from incident_bot.services.investigation_service import InvestigationService
from incident_bot.schemas.investigation import (
    InvestigationSummary,
    InvestigationDetail,
)
router = APIRouter()


@router.post("/", status_code=status.HTTP_202_ACCEPTED)
def start_investigation(
    data: InvestigationRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    graph = request.app.state.graph
    thread_id = str(uuid4())

    InvestigationService.create(
        db,
        thread_id,
        data.incident,
    )

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    try:
        result = graph.invoke(
            {
                "messages": [HumanMessage(content=data.incident)],
                "incident_id": thread_id,
            },
            config=config,
        )

        report = result.get("report")

        InvestigationService.update(
            db,
            thread_id,
            status="awaiting_approval",
            report=report.model_dump(mode="json") if report else None,
        )

        return {
            "thread_id": thread_id,
            "status": "awaiting_approval",
            "report": report,
        }

    except Exception:
        InvestigationService.update(
            db,
            thread_id,
            status="failed",
        )
        raise


@router.post("/{thread_id}/approval")
def submit_approval(
    thread_id: str,
    decision: ApprovalRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    graph = request.app.state.graph

    investigation = InvestigationService.get_by_id(db, thread_id)

    if investigation is None:
        raise HTTPException(status_code=404, detail="Investigation not found")

    if investigation.status != "awaiting_approval":
        raise HTTPException(
            status_code=409,
            detail="Investigation is not awaiting approval",
        )

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    current_state = graph.get_state(config)

    if "approval" not in current_state.next:
        raise HTTPException(
            status_code=409,
            detail="Investigation is not awaiting approval",
        )

    result = graph.invoke(
        Command(resume={"approved": decision.approved}),
        config=config,
    )

    plan = result.get("remediation_plan")

    final_status = "approved" if decision.approved else "rejected"

    InvestigationService.update(
        db,
        thread_id,
        status=final_status,
        remediation_plan=plan.model_dump(mode="json") if plan else None,
    )

    return {
        "thread_id": thread_id,
        "status": final_status,
        "remediation_plan": plan,
    }


@router.get(
    "/",
    response_model=list[InvestigationSummary],
)
def get_investigations(db: Session = Depends(get_db)):
    return InvestigationService.get_all(db)


@router.get(
    "/{thread_id}",
    response_model=InvestigationDetail,
)
def get_investigation(
    thread_id: str,
    db: Session = Depends(get_db),
):
    investigation = InvestigationService.get_by_id(db, thread_id)

    if investigation is None:
        raise HTTPException(
            status_code=404,
            detail="Investigation not found",
        )

    return investigation
