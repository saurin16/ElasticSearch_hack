#!/usr/bin/env python3
"""
01_create_indices.py — Create Elasticsearch indices for IncidentIQ

Creates:
  - app-logs: Application logs (errors, warnings, info)
  - infra-metrics: Infrastructure metrics (CPU, memory, disk)
  - incidents: Incident records (created by the agent)
  - runbooks: Remediation knowledge base
"""

import os
import json
import requests
from dotenv import load_dotenv

# Load .env from project root (parent of scripts/); override=True so .env wins over shell env
_script_dir = os.path.dirname(os.path.abspath(__file__))
_env_path = os.path.abspath(os.path.join(_script_dir, "..", ".env"))
load_dotenv(_env_path, override=True)

ES_URL = os.getenv("ELASTICSEARCH_URL")
API_KEY = (os.getenv("API_KEY") or "").strip()
headers = {
    "Content-Type": "application/json",
    "Authorization": f"ApiKey {API_KEY}"
}


def create_index(name, mappings):
    """Create an index, deleting it first if it exists."""
    # Delete if exists
    requests.delete(f"{ES_URL}/{name}", headers=headers)

    resp = requests.put(
        f"{ES_URL}/{name}",
        headers=headers,
        json={"mappings": mappings}
    )
    if resp.status_code in (200, 201):
        print(f"[OK] Created index: {name}")
    else:
        print(f"[FAIL] {name}: {resp.status_code} {resp.text}")


# === APP LOGS INDEX ===
create_index("app-logs", {
    "properties": {
        "@timestamp": {"type": "date"},
        "service.name": {"type": "keyword"},
        "host.name": {"type": "keyword"},
        "log.level": {"type": "keyword"},
        "message": {"type": "text", "fields": {"keyword": {"type": "keyword", "ignore_above": 512}}},
        "error.type": {"type": "keyword"},
        "error.message": {"type": "text"},
        "http.response.status_code": {"type": "integer"},
        "url.path": {"type": "keyword"},
        "trace.id": {"type": "keyword"},
        "event.duration": {"type": "long"},
        "event.category": {"type": "keyword"}
    }
})

# === INFRASTRUCTURE METRICS INDEX ===
create_index("infra-metrics", {
    "properties": {
        "@timestamp": {"type": "date"},
        "host.name": {"type": "keyword"},
        "service.name": {"type": "keyword"},
        "system.cpu.total.pct": {"type": "float"},
        "system.memory.used.pct": {"type": "float"},
        "system.memory.total": {"type": "long"},
        "system.disk.used.pct": {"type": "float"},
        "system.network.in.bytes": {"type": "long"},
        "system.network.out.bytes": {"type": "long"},
        "container.name": {"type": "keyword"},
        "kubernetes.pod.name": {"type": "keyword"},
        "cloud.region": {"type": "keyword"}
    }
})

# === INCIDENTS INDEX ===
create_index("incidents", {
    "properties": {
        "@timestamp": {"type": "date"},
        "incident.id": {"type": "keyword"},
        "incident.title": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
        "incident.severity": {"type": "keyword"},
        "incident.status": {"type": "keyword"},
        "incident.root_cause": {"type": "text"},
        "incident.affected_services": {"type": "keyword"},
        "incident.affected_hosts": {"type": "keyword"},
        "incident.remediation": {"type": "text"},
        "incident.timeline": {"type": "text"},
        "incident.created_by": {"type": "keyword"},
        "incident.resolved_at": {"type": "date"}
    }
})

# === RUNBOOKS INDEX ===
create_index("runbooks", {
    "properties": {
        "title": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
        "category": {"type": "keyword"},
        "severity": {"type": "keyword"},
        "symptoms": {"type": "text"},
        "root_cause": {"type": "text"},
        "remediation_steps": {"type": "text"},
        "prevention": {"type": "text"},
        "tags": {"type": "keyword"}
    }
})

print("\nAll indices created successfully!")
print("Next: Run 02_load_runbooks.py")
