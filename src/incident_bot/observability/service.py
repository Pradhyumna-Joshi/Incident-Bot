
from incident_bot.observability.data import LOGS, METRICS, RUNBOOKS


def get_service_logs(
    service_name: str,
    severity: str | None = None,
    contains: str | None = None,
    limit: int = 20,
) -> list[dict]:
    results = [
        log
        for log in LOGS
        if log["service"].lower() == service_name.lower()
    ]

    if severity:
        results = [
            log for log in results
            if log["severity"].lower() == severity.lower()
        ]

    if contains:
        results = [
            log for log in results
            if contains.lower() in log["message"].lower()
        ]

    return results[:max(0, limit)]


def get_service_metrics(service_name: str) -> dict:
    metrics = METRICS.get(service_name.lower())

    if metrics is None:
        return {
            "service": service_name,
            "error": "No metrics available for this service",
        }

    return metrics


def search_runbooks(query: str) -> list[dict]:
    query_words = set(query.lower().split())
    results = []

    for runbook in RUNBOOKS:
        searchable_text = " ".join([
            runbook["title"],
            runbook["service"],
            *runbook["symptoms"],
        ]).lower()

        score = sum(
            word in searchable_text
            for word in query_words
        )

        if score > 0:
            results.append((score, runbook))

    results.sort(key=lambda item: item[0], reverse=True)

    return [runbook for _, runbook in results]
