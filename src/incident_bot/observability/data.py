
LOGS = [
    {
        "timestamp": "2026-12-14T10:02:00Z",
        "service": "payment-service",
        "severity": "ERROR",
        "message": "Database connection acquisition timeout after 5 seconds",
    },
    {
        "timestamp": "2026-12-14T10:03:00Z",
        "service": "payment-service",
        "severity": "ERROR",
        "message": "HTTP 500 while processing payment: connection pool exhausted",
    },
    {
        "timestamp": "2026-12-14T10:04:00Z",
        "service": "payment-service",
        "severity": "WARNING",
        "message": "Request latency exceeded 3000ms",
    },
    {
        "timestamp": "2026-12-14T10:05:00Z",
        "service": "payment-service",
        "severity": "ERROR",
        "message": "Failed to acquire database connection from pool",
    },
    {
        "timestamp": "2026-12-14T10:06:00Z",
        "service": "payment-service",
        "severity": "INFO",
        "message": "Deployment payment-service:v2.4.1 completed",
    },
    {
        "timestamp": "2026-12-14T10:07:00Z",
        "service": "payment-service",
        "severity": "ERROR",
        "message": "Database connection acquisition timeout after 5 seconds",
    },
]

METRICS = {
    "payment-service": {
        "window_minutes": 30,
        "metrics": [
            {
                "name": "http_5xx_rate",
                "value": 18.5,
                "unit": "%",
                "baseline": 0.5,
            },
            {
                "name": "p95_latency",
                "value": 4200,
                "unit": "ms",
                "baseline": 250,
            },
            {
                "name": "db_connection_pool_utilization",
                "value": 100,
                "unit": "%",
                "baseline": 45,
            },
            {
                "name": "db_cpu_utilization",
                "value": 32,
                "unit": "%",
                "baseline": 35,
            },
            {
                "name": "payment_gateway_latency",
                "value": 180,
                "unit": "ms",
                "baseline": 175,
            },
        ],
    }
}

RUNBOOKS = [
    {
        "id": "RB-001",
        "title": "Database Connection Pool Exhaustion",
        "service": "payment-service",
        "symptoms": [
            "connection pool exhausted",
            "database connection timeout",
            "high request latency",
        ],
        "steps": [
            "Inspect active and idle database connections.",
            "Check whether connections are being returned to the pool.",
            "Review recent deployments for connection lifecycle changes.",
            "Check database pool configuration.",
            "Increase pool capacity only after verifying database capacity.",
        ],
    },
    {
        "id": "RB-002",
        "title": "Payment Gateway Degradation",
        "service": "payment-service",
        "symptoms": [
            "payment gateway timeout",
            "external provider latency",
            "payment failures",
        ],
        "steps": [
            "Inspect payment gateway response times.",
            "Check provider availability.",
            "Review retry and timeout configuration.",
            "Verify circuit breaker behaviour.",
        ],
    },
]
