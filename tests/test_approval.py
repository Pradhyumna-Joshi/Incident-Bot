from uuid import uuid4

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from langchain_core.messages import HumanMessage

from incident_bot.agent.graph import build_graph


def test_approval_pause_and_resume():
    checkpointer = InMemorySaver()
    graph = build_graph(checkpointer)

    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(
                    content="Payment service has elevated latency "
                    "and intermittent HTTP 500 errors."
                )
            ],
            "incident_id": str(uuid4()),
        },
        config=config,
    )

    # Graph should pause at the approval interrupt.
    assert graph.get_state(config).next == ("approval",)

    # Resume with human approval.
    result = graph.invoke(
        Command(resume={"approved": True}),
        config=config,
    )
