#!/usr/bin/env python3
"""
04_create_tools.py — Create custom ES|QL tools in Elastic Agent Builder

Creates 5 investigation tools:
  1. search_error_logs     — Scan for errors across services
  2. get_error_details     — Drill into specific service errors
  3. analyze_host_metrics  — Check CPU/memory/disk per host
  4. correlate_timeline    — Time-series correlation of metrics
  5. search_runbooks       — Find remediation procedures
"""

import os
import json
import requests
from dotenv import load_dotenv

_script_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.abspath(os.path.join(_script_dir, "..", ".env")), override=True)

KIBANA_URL = os.getenv("KIBANA_URL")
API_KEY = os.getenv("API_KEY")

headers = {
    "Content-Type": "application/json",
    "Authorization": f"ApiKey {API_KEY}",
    "kbn-xsrf": "true"
}

TOOLS = [
    {
        "name": "search_error_logs",
        "description": "Search application error and warning logs within a time window. Returns error counts grouped by service, error type, and log level. Use this FIRST when investigating an incident to understand the blast radius — which services are affected and what types of errors are occurring.",
        "type": "esql",
        "configuration": {
            "query": """FROM app-logs
| WHERE log.level IN ("ERROR", "FATAL", "WARN")
| STATS error_count = COUNT(*), latest = MAX(@timestamp) BY service.name, error.type, log.level
| SORT error_count DESC
| LIMIT 20"""
        }
    },
    {
        "name": "get_error_details",
        "description": "Get detailed error log messages for a specific service. Use this AFTER search_error_logs to drill into the actual error messages, stack traces, and HTTP status codes for the most affected service. Provide the service name as parameter.",
        "type": "esql",
        "configuration": {
            "query": """FROM app-logs
| WHERE service.name == ?service_name AND log.level IN ("ERROR", "FATAL")
| KEEP @timestamp, service.name, host.name, log.level, message, error.type, error.message, http.response.status_code
| SORT @timestamp DESC
| LIMIT 25"""
        },
        "params": {
            "service_name": {
                "type": "string",
                "description": "The service name to investigate (e.g. payment-service)"
            }
        }
    },
    {
        "name": "analyze_host_metrics",
        "description": "Analyze infrastructure metrics (CPU, memory, disk) for all hosts. Shows average and peak values. Use this to identify which hosts are under stress and correlate with application errors.",
        "type": "esql",
        "configuration": {
            "query": """FROM infra-metrics
| STATS avg_cpu = AVG(system.cpu.total.pct), max_cpu = MAX(system.cpu.total.pct), avg_mem = AVG(system.memory.used.pct), max_mem = MAX(system.memory.used.pct), avg_disk = AVG(system.disk.used.pct) BY host.name
| SORT max_cpu DESC
| LIMIT 10"""
        }
    },
    {
        "name": "correlate_host_timeline",
        "description": "Get a time-series view of CPU and memory for a specific host, bucketed in 5-minute intervals. Use this to see WHEN a host started showing stress and correlate it with the error timeline.",
        "type": "esql",
        "configuration": {
            "query": """FROM infra-metrics
| WHERE host.name == ?host_name
| STATS avg_cpu = AVG(system.cpu.total.pct), avg_mem = AVG(system.memory.used.pct) BY bucket = BUCKET(@timestamp, 5 minutes)
| SORT bucket DESC
| LIMIT 36"""
        },
        "params": {
            "host_name": {
                "type": "string",
                "description": "The host name to analyze (e.g. db-primary-01)"
            }
        }
    },
    {
        "name": "search_runbooks",
        "description": "Search the IT operations runbook knowledge base for remediation procedures. Matches against runbook titles, symptoms, and categories. Use this after identifying the root cause to find established remediation steps.",
        "type": "esql",
        "configuration": {
            "query": """FROM runbooks
| WHERE category == ?search_term
| KEEP title, severity, symptoms, root_cause, remediation_steps, prevention
| LIMIT 5"""
        },
        "params": {
            "search_term": {
                "type": "string",
                "description": "Category or term to match (e.g. database, network, application)"
            }
        }
    }
]


def create_tool(tool_def):
    """Create a tool via the Agent Builder API (Serverless schema: id, type, description, configuration, tags)."""
    config = dict(tool_def["configuration"])
    config["params"] = tool_def.get("params") or {}
    payload = {
        "id": tool_def["name"],
        "type": tool_def["type"],
        "description": tool_def["description"],
        "configuration": config,
        "tags": tool_def.get("tags", []),
    }

    resp = requests.post(
        f"{KIBANA_URL}/api/agent_builder/tools",
        headers=headers,
        json=payload
    )

    if resp.status_code in (200, 201):
        print(f"  [OK] Created tool: {tool_def['name']}")
        return True
    elif resp.status_code == 409 or "already exists" in (resp.text or ""):
        print(f"  Tool already exists: {tool_def['name']} (skipping)")
        return True
    else:
        print(f"  [FAIL] {tool_def['name']}: {resp.status_code}")
        print(f"     {resp.text[:200]}")
        return False


if __name__ == "__main__":
    print("Creating Agent Builder tools...\n")

    success = 0
    for tool in TOOLS:
        if create_tool(tool):
            success += 1

    print(f"\n[OK] Created {success}/{len(TOOLS)} tools")

    if success < len(TOOLS):
        print("\nIf API creation fails, you can create tools manually in Kibana:")
        print("   Agents -> Manage Tools -> + New Tool")
        print("   Copy the ES|QL queries from configs/tools.json")

    # Also save tool definitions for reference
    with open("configs/tools.json", "w") as f:
        json.dump(TOOLS, f, indent=2)
    print("\nTool definitions saved to configs/tools.json")
    print("\nNext: Run 05_create_agent.py")
