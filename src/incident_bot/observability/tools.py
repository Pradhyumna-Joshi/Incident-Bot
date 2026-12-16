
from langchain_core.tools import tool

from incident_bot.observability.service import (
    get_service_logs,
    get_service_metrics,
    search_runbooks,
)


@tool
def inspect_logs(
    service_name: str,
    severity: str | None = None,
    contains: str | None = None,
    limit: int = 20,
) -> list[dict]:
    """Inspect application logs for a service.

    Use this to investigate errors, warnings, exceptions,
    timeouts, and other application events.

    Args:
        service_name: Name of the service to inspect.
        severity: Optional log severity filter: ERROR, WARNING, INFO.
        contains: Optional text to search for in log messages.
        limit: Maximum number of logs to return.
    """
    return get_service_logs(
        service_name=service_name,
        severity=severity,
        contains=contains,
        limit=limit,
    )


@tool
def inspect_metrics(service_name: str) -> dict:
    """Inspect service metrics and compare them with baselines.

    Use this to investigate latency, error rates,
    database utilization, and resource consumption.

    Args:
        service_name: Name of the service to inspect.
    """
    return get_service_metrics(service_name)


@tool
def search_operational_runbooks(query: str) -> list[dict]:
    """Search operational runbooks for troubleshooting guidance.

    Use this to find relevant investigation procedures
    and remediation recommendations.

    Args:
        query: Symptoms or technical issue to search for.
    """
    return search_runbooks(query)


OBSERVABILITY_TOOLS = [
    inspect_logs,
    inspect_metrics,
    search_operational_runbooks,
]
