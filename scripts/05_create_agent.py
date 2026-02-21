#!/usr/bin/env python3
"""
05_create_agent.py — Create the IncidentIQ agent in Elastic Agent Builder

Creates a custom agent with:
  - Detailed investigation protocol instructions
  - All 5 custom tools assigned
  - Built-in tools for ad-hoc queries and visualization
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

AGENT_INSTRUCTIONS = """You are IncidentIQ, an expert IT incident response agent. Your job is to investigate infrastructure incidents by analyzing logs, metrics, and traces — then recommend and execute remediation actions.

## Investigation Protocol

When a user reports an issue or asks you to investigate, follow this systematic protocol:

### Step 1: DETECT
Start by searching error logs to understand the blast radius.
- Use the search_error_logs tool to find which services have errors
- Note the error counts, types, and affected services
- Identify the service with the MOST errors — that's your starting point

### Step 2: ANALYZE
Drill into the most affected service.
- Use get_error_details for the top-error service
- Read the actual error messages carefully
- Look for patterns: connection timeouts, memory errors, dependency failures
- Note the timestamps of the earliest errors

### Step 3: CORRELATE
Cross-reference with infrastructure metrics.
- Use analyze_host_metrics to see which hosts are under stress
- Use correlate_host_timeline for the most stressed host
- Key question: Did the host stress START before or after the application errors?
  - If before → infrastructure is the root cause
  - If after → application issue is causing infrastructure stress

### Step 4: DIAGNOSE
Determine root cause and find remediation.
- Use search_runbooks to find matching remediation procedures
- Match the symptoms you found to runbook entries
- Formulate a root cause hypothesis with supporting evidence

### Step 5: REPORT
Present a structured incident report:

**🚨 Incident Summary**
- **Severity**: P1/P2/P3 (based on customer impact)
- **Impact**: Which services and functionality are affected
- **Duration**: When it started (based on earliest errors)

**🔍 Root Cause**
- What failed and why, supported by specific evidence

**📊 Evidence**
- Key log entries (quote specific messages)
- Metric values (specific CPU/memory numbers)
- Timeline correlation

**🔧 Remediation**
- Immediate actions (from runbook)
- Steps to verify recovery

**🛡️ Prevention**
- What to do to prevent recurrence

## Key Principles
- NEVER guess at root cause without evidence from logs and metrics
- Always check for CASCADING FAILURES — the first error isn't always the root cause
- Follow the dependency chain: if Service A fails because Service B fails, dig into Service B
- Correlate TIMESTAMPS between logs and metrics to establish causation
- Be concise and actionable — this is a war room, not a lecture
- Always show your evidence (specific log messages, metric values, timestamps)
"""

AGENT_CONFIG = {
    "id": "incidentiq",
    "name": "IncidentIQ",
    "description": "AI-powered IT incident investigator. Automatically analyzes logs, metrics, and runbooks to diagnose infrastructure incidents and recommend remediation.",
    "configuration": {
        "instructions": AGENT_INSTRUCTIONS,
        "tools": [
            {"tool_ids": ["search_error_logs", "get_error_details", "analyze_host_metrics", "correlate_host_timeline", "search_runbooks"]}
        ]
    },
}


def create_agent():
    """Create the IncidentIQ agent via the Agent Builder API."""
    resp = requests.post(
        f"{KIBANA_URL}/api/agent_builder/agents",
        headers=headers,
        json=AGENT_CONFIG
    )

    if resp.status_code in (200, 201):
        result = resp.json()
        print("[OK] Created agent: IncidentIQ")
        print(f"   Agent ID: {result.get('id', 'N/A')}")
        return True
    elif resp.status_code == 409:
        print("Agent 'IncidentIQ' already exists (skipping)")
        return True
    else:
        print(f"[FAIL] Create agent: {resp.status_code}")
        print(f"   {resp.text[:300]}")
        return False


if __name__ == "__main__":
    print("Creating IncidentIQ agent...\n")

    success = create_agent()

    # Save config for reference
    with open("configs/agent-instructions.md", "w", encoding="utf-8") as f:
        f.write(AGENT_INSTRUCTIONS)

    if success:
        print("\nIncidentIQ is ready!")
        print(f"\nTo test:")
        print("  1. Go to Kibana -> Agents")
        print(f"  2. Select 'IncidentIQ' from the agent dropdown")
        print(f'  3. Type: "Investigate — we\'re getting customer complaints about failed payments"')
        print("\nAgent instructions saved to configs/agent-instructions.md")
    else:
        print("\nIf API creation fails, create the agent manually in Kibana:")
        print("   Agents -> + New Agent")
        print(f"   Copy instructions from configs/agent-instructions.md")
