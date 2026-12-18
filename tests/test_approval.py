
import pytest

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from incident_bot.agent.approval import request_approval
from incident_bot.agent.graph import AgentState
from incident_bot.schemas.investigation import (
    InvestigationReport,
    Confidence,
)


def create_test_graph():
    builder = StateGraph(AgentState)

    builder.add_node("approval", request_approval)
    builder.add_edge(START, "approval")
    builder.add_edge("approval", END)

    checkpointer = MemorySaver()
    graph = builder.compile(checkpointer=checkpointer)

    return graph


def create_initial_state():
    report = InvestigationReport(
        summary="Payment service is experiencing elevated latency.",
        observed_symptoms=[
            "High HTTP 500 rate",
            "Elevated database connection wait time",
        ],
        root_cause="Database connection pool exhaustion",
        confidence=Confidence.HIGH,
        evidence=[],
        recommended_actions=[
            "Increase the database connection pool limit",
            "Investigate connection leaks",
        ],
    )

    return {
        "messages": [],
        "incident_id": "test-incident-001",
        "report": report,
        "remediation_plan": None,
    }


@pytest.mark.parametrize(
    ("approved", "expected_status"),
    [
        (True, "approved"),
        (False, "rejected"),
    ],
)
def test_approval_interrupt_and_resume(approved, expected_status):
    graph = create_test_graph()

    config = {
        "configurable": {
            "thread_id": "test-thread-001",
        }
    }

    # Start execution. It should pause at the approval node.
    graph.invoke(create_initial_state(), config=config)

    paused_state = graph.get_state(config)

    assert "approval" in paused_state.next

    # Resume the interrupted execution with the human decision.
    result = graph.invoke(
        Command(resume={"approved": approved}),
        config=config,
    )

    # Verify that the graph completed and saved the decision.
    final_state = graph.get_state(config)

    assert final_state.next == ()
    assert result["remediation_plan"].approval_status.value == expected_status
