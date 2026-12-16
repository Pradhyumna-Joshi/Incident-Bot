import operator
from typing import TypedDict, Annotated

from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, BaseMessage
from langgraph.graph import START, END, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from incident_bot.agent.approval import request_approval
from incident_bot.observability.tools import OBSERVABILITY_TOOLS
from incident_bot.schemas.investigation import InvestigationReport
from incident_bot.schemas.remediation import RemediationPlan


SYSTEM_PROMPT = """
You are IncidentIQ, an experienced Site Reliability Engineer.

Investigate production incidents using the available observability tools.

Guidelines:
1. Inspect relevant logs, metrics and runbooks.
2. Gather evidence before proposing a root cause.
3. Distinguish confirmed facts from hypotheses.
4. Do not invent evidence.
5. Investigate further if evidence is insufficient.
6. Never execute remediation actions.
7. Do not claim certainty when evidence is inconclusive.

When sufficient evidence is collected, provide a concise
investigation conclusion.
"""


llm = ChatOllama(
    model="gemma4",
    temperature=0,
)

llm_with_tools = llm.bind_tools(OBSERVABILITY_TOOLS)

report_llm = llm.with_structured_output(InvestigationReport)


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]
    incident_id: str
    remediation_plan: RemediationPlan | None
    report: InvestigationReport | None


def call_agent(state: AgentState):
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        *state["messages"],
    ]

    response = llm_with_tools.invoke(messages)

    return {"messages": [response]}


def finalize_investigation(state: AgentState):
    messages = [
        SystemMessage(
            content="""
            Produce a structured incident investigation report.

            Use only evidence present in the conversation and tool results.
            Do not invent observations or claim unsupported conclusions.

            If the root cause is uncertain, say so explicitly.
            Include unresolved questions when evidence is insufficient.
            """
        ),
        *state["messages"],
    ]

    report = report_llm.invoke(messages)

    return {"report": report}


builder = StateGraph(AgentState)

builder.add_node("agent", call_agent)
builder.add_node("tools", ToolNode(OBSERVABILITY_TOOLS))
builder.add_node("finalize", finalize_investigation)
builder.add_node("approval", request_approval)

builder.add_edge(START, "agent")

builder.add_conditional_edges(
    "agent",
    tools_condition,
    {
        "tools": "tools",
        END: "finalize",
    },
)

builder.add_edge("tools", "agent")
builder.add_edge("finalize", "approval")
builder.add_edge("approval", END)


def build_graph(checkpointer):
    return builder.compile(checkpointer)
