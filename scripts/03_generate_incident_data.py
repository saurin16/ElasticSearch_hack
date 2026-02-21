#!/usr/bin/env python3
"""
03_generate_incident_data.py — Generate realistic infrastructure incident data

Scenario: Database Connection Pool Exhaustion
- 2 hours of normal operations across 5 services and 6 hosts
- Then: payment-service starts throwing connection timeout errors
- db-primary-01 CPU spikes to 95%, memory climbs
- Cascading failures to order-service and inventory-service
- HTTP 500/503 error rate climbs across the board
"""

import os
import json
import random
import requests
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

_script_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.abspath(os.path.join(_script_dir, "..", ".env")), override=True)

ES_URL = os.getenv("ELASTICSEARCH_URL")
API_KEY = os.getenv("API_KEY")

headers = {
    "Content-Type": "application/json",
    "Authorization": f"ApiKey {API_KEY}"
}

# Service topology
SERVICES = ["payment-service", "order-service", "inventory-service", "api-gateway", "auth-service"]
HOSTS = ["web-01", "web-02", "app-01", "app-02", "db-primary-01", "db-replica-01"]
APP_HOSTS = ["web-01", "web-02", "app-01", "app-02"]
PATHS = ["/api/orders", "/api/payments", "/api/inventory", "/api/auth/token", "/api/products", "/health"]

# Timing
NOW = datetime.now(timezone.utc)
INCIDENT_START = NOW - timedelta(hours=1)  # incident started 1 hour ago
NORMAL_START = NOW - timedelta(hours=3)     # normal ops started 3 hours ago


def bulk_index(index, docs):
    """Bulk index documents in batches of 500."""
    batch_size = 500
    total = 0
    for i in range(0, len(docs), batch_size):
        batch = docs[i:i + batch_size]
        body = ""
        for doc in batch:
            body += json.dumps({"index": {"_index": index}}) + "\n"
            body += json.dumps(doc) + "\n"
        resp = requests.post(f"{ES_URL}/_bulk", headers=headers, data=body)
        result = resp.json()
        if result.get("errors"):
            err_count = sum(1 for item in result["items"] if item["index"].get("error"))
            print(f"  Batch {i//batch_size + 1}: {err_count} errors")
        total += len(batch)
    print(f"[OK] Indexed {total} documents to '{index}'")


def generate_normal_logs():
    """Generate 2 hours of healthy application logs."""
    logs = []
    for _ in range(600):
        ts = NORMAL_START + timedelta(seconds=random.randint(0, 7200))
        service = random.choice(SERVICES)
        host = random.choice(APP_HOSTS)

        logs.append({
            "@timestamp": ts.isoformat(),
            "service.name": service,
            "host.name": host,
            "log.level": random.choices(["INFO", "DEBUG", "WARN"], weights=[80, 15, 5])[0],
            "message": random.choice([
                f"Request processed successfully in {random.randint(10, 180)}ms",
                f"Cache hit for session {random.randint(1000, 9999)}",
                "Health check passed",
                f"Database query completed in {random.randint(5, 80)}ms",
                f"Payment processed for order #{random.randint(10000, 99999)}",
                f"Inventory check completed for SKU-{random.randint(100, 999)}",
                f"User {random.randint(1000, 50000)} authenticated successfully",
                f"Order #{random.randint(10000, 99999)} created, total: ${random.uniform(10, 500):.2f}",
                f"Rate limiter: 42/{random.randint(100, 200)} requests this window",
                "Connection pool stats: 12/50 active, 38 idle",
            ]),
            "http.response.status_code": random.choices([200, 201, 204, 304], weights=[60, 20, 10, 10])[0],
            "url.path": random.choice(PATHS),
            "event.duration": random.randint(5_000_000, 200_000_000),  # 5-200ms in nanos
            "event.category": "web"
        })
    return logs


def generate_incident_logs():
    """Generate 1 hour of escalating incident logs."""
    logs = []

    for _ in range(400):
        ts = INCIDENT_START + timedelta(seconds=random.randint(0, 3600))
        minutes_in = (ts - INCIDENT_START).total_seconds() / 60

        # Phase 1: Early warnings (0-10 min)
        if minutes_in < 10:
            logs.append({
                "@timestamp": ts.isoformat(),
                "service.name": "payment-service",
                "host.name": "app-01",
                "log.level": "WARN",
                "message": random.choice([
                    f"Database connection pool nearing capacity - {random.randint(42, 48)}/50 connections in use",
                    f"Slow database query detected: SELECT * FROM transactions took {random.randint(2000, 5000)}ms",
                    f"Connection checkout time: {random.randint(800, 3000)}ms (threshold: 1000ms)",
                    "Thread pool saturation warning: 85% of worker threads blocked on DB I/O",
                ]),
                "error.type": "ConnectionPoolWarning",
                "http.response.status_code": 200,
                "url.path": "/api/payments",
                "event.duration": random.randint(800_000_000, 3_000_000_000),
                "event.category": "web"
            })

        # Phase 2: Active incident (10-30 min)
        elif minutes_in < 30:
            service = random.choices(
                ["payment-service", "order-service", "api-gateway"],
                weights=[60, 30, 10]
            )[0]
            host = random.choice(["app-01", "app-02"])
            logs.append({
                "@timestamp": ts.isoformat(),
                "service.name": service,
                "host.name": host,
                "log.level": "ERROR",
                "message": random.choice([
                    "FATAL: connection pool exhausted — cannot acquire connection after 30000ms timeout",
                    "java.sql.SQLException: Cannot get a connection, pool error Timeout waiting for idle object",
                    "Transaction failed: unable to reach database within timeout period",
                    "Circuit breaker OPEN for database connections — failing fast",
                    f"HikariPool-1 - Connection is not available, request timed out after {random.randint(29000, 31000)}ms",
                    "org.postgresql.util.PSQLException: Connection to db-primary-01:5432 refused",
                    f"Downstream dependency payment-service returned HTTP 503 after {random.randint(30, 60)}s",
                    "CRITICAL: Payment processing halted — all database connections exhausted",
                ]),
                "error.type": random.choice([
                    "ConnectionTimeoutException",
                    "SQLException",
                    "CircuitBreakerOpenException",
                    "HikariPoolTimeoutException"
                ]),
                "error.message": "Connection pool exhausted on db-primary-01:5432",
                "http.response.status_code": random.choice([500, 503, 504]),
                "url.path": random.choice(["/api/payments", "/api/orders"]),
                "event.duration": random.randint(30_000_000_000, 62_000_000_000),
                "event.category": "web"
            })

        # Phase 3: Cascading failures (30-60 min)
        else:
            service = random.choice(SERVICES)
            host = random.choice(APP_HOSTS)
            logs.append({
                "@timestamp": ts.isoformat(),
                "service.name": service,
                "host.name": host,
                "log.level": random.choices(["ERROR", "FATAL"], weights=[70, 30])[0],
                "message": random.choice([
                    f"Service degraded — upstream dependency {random.choice(['payment-service', 'order-service'])} failures detected",
                    "Health check FAILED — database unreachable from this host",
                    f"Request queue overflow — dropping requests (queue depth: {random.randint(500, 2000)})",
                    f"GC pause detected: {random.randint(3000, 8000)}ms (threshold: 2000ms)",
                    f"Customer-facing error rate: {random.randint(45, 78)}% (threshold: 5%)",
                    "Circuit breaker for order-service OPEN — too many failures in window",
                    f"HTTP connection pool to payment-service exhausted ({random.randint(50, 100)}/{random.randint(50, 100)} connections used)",
                    "Kubernetes readiness probe failed — pod will be removed from service",
                    f"Memory pressure critical: {random.randint(88, 96)}% heap used, frequent full GCs",
                ]),
                "error.type": random.choice(["CascadeFailure", "ServiceDegradation", "HealthCheckFailure"]),
                "error.message": "Cascading failure originating from database connection pool exhaustion",
                "http.response.status_code": random.choice([500, 502, 503, 504]),
                "url.path": random.choice(PATHS),
                "event.duration": random.randint(30_000_000_000, 120_000_000_000),
                "event.category": "web"
            })

    # Also sprinkle in some successful requests during incident (not everything fails)
    for _ in range(100):
        ts = INCIDENT_START + timedelta(seconds=random.randint(0, 3600))
        logs.append({
            "@timestamp": ts.isoformat(),
            "service.name": random.choice(["auth-service", "api-gateway"]),
            "host.name": random.choice(["web-01", "web-02"]),
            "log.level": "INFO",
            "message": random.choice([
                "Request processed successfully (cached response)",
                "Static asset served",
                "Health check passed (no DB dependency)",
            ]),
            "http.response.status_code": 200,
            "url.path": random.choice(["/health", "/api/auth/token", "/static"]),
            "event.duration": random.randint(1_000_000, 50_000_000),
            "event.category": "web"
        })

    return logs


def generate_normal_metrics():
    """Generate 2 hours of healthy infrastructure metrics (1 data point per minute per host)."""
    metrics = []
    for host in HOSTS:
        for minute in range(120):
            ts = NORMAL_START + timedelta(minutes=minute)
            is_db = host.startswith("db-")
            metrics.append({
                "@timestamp": ts.isoformat(),
                "host.name": host,
                "service.name": "postgresql" if is_db else random.choice(SERVICES),
                "system.cpu.total.pct": round(random.uniform(0.12, 0.40), 3),
                "system.memory.used.pct": round(random.uniform(0.35, 0.60), 3),
                "system.disk.used.pct": round(random.uniform(0.25, 0.45), 3),
                "system.network.in.bytes": random.randint(100_000, 5_000_000),
                "system.network.out.bytes": random.randint(100_000, 5_000_000),
            })
    return metrics


def generate_incident_metrics():
    """Generate 1 hour of incident metrics showing db-primary-01 under extreme stress."""
    metrics = []
    for minute in range(60):
        ts = INCIDENT_START + timedelta(minutes=minute)

        for host in HOSTS:
            # Default normal values
            cpu = round(random.uniform(0.15, 0.40), 3)
            mem = round(random.uniform(0.40, 0.60), 3)
            disk = round(random.uniform(0.30, 0.50), 3)

            if host == "db-primary-01":
                # Database server under extreme stress — CPU climbs over time
                cpu = round(min(0.45 + (minute * 0.009) + random.uniform(-0.02, 0.03), 0.98), 3)
                mem = round(min(0.55 + (minute * 0.006) + random.uniform(-0.02, 0.02), 0.96), 3)
                disk = round(min(0.42 + (minute * 0.001), 0.62), 3)  # WAL growth

            elif host == "db-replica-01":
                # Replica shows some stress from replication lag
                cpu = round(min(0.30 + (minute * 0.004) + random.uniform(-0.02, 0.02), 0.70), 3)
                mem = round(random.uniform(0.50, 0.65), 3)

            elif host in ["app-01", "app-02"] and minute > 12:
                # App hosts stressed by connection wait threads
                cpu = round(min(0.35 + (minute * 0.006) + random.uniform(-0.03, 0.03), 0.85), 3)
                mem = round(min(0.50 + (minute * 0.004) + random.uniform(-0.02, 0.02), 0.88), 3)

            elif host in ["web-01", "web-02"] and minute > 25:
                # Web hosts show mild stress from queued requests
                cpu = round(random.uniform(0.35, 0.55), 3)
                mem = round(random.uniform(0.50, 0.70), 3)

            metrics.append({
                "@timestamp": ts.isoformat(),
                "host.name": host,
                "service.name": "postgresql" if host.startswith("db-") else random.choice(SERVICES),
                "system.cpu.total.pct": cpu,
                "system.memory.used.pct": mem,
                "system.disk.used.pct": disk,
                "system.network.in.bytes": random.randint(100_000, 10_000_000),
                "system.network.out.bytes": random.randint(100_000, 10_000_000),
            })
    return metrics


if __name__ == "__main__":
    print("Generating synthetic incident data...\n")

    print("Phase 1: Normal operation logs (600 docs)...")
    normal_logs = generate_normal_logs()

    print("Phase 2: Incident logs (500 docs)...")
    incident_logs = generate_incident_logs()

    print("Phase 3: Normal metrics (720 docs)...")
    normal_metrics = generate_normal_metrics()

    print("Phase 4: Incident metrics (360 docs)...")
    incident_metrics = generate_incident_metrics()

    print("\nIndexing to Elasticsearch...\n")
    bulk_index("app-logs", normal_logs + incident_logs)
    bulk_index("infra-metrics", normal_metrics + incident_metrics)

    total = len(normal_logs) + len(incident_logs) + len(normal_metrics) + len(incident_metrics)
    print(f"\nDone! Generated {total} total documents")
    print(f"  app-logs: {len(normal_logs) + len(incident_logs)} documents")
    print(f"  infra-metrics: {len(normal_metrics) + len(incident_metrics)} documents")
    print(f"\nIncident scenario: Database connection pool exhaustion")
    print(f"   Started: ~1 hour ago | Root cause: db-primary-01")
    print(f"\nNext: Run 04_create_tools.py")
