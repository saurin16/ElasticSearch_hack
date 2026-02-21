# 🚨 IncidentIQ — AI-Powered IT Incident Response Agent

> **From alert to resolution in minutes, not hours.**

IncidentIQ is an AI incident response agent built on **Elastic Agent Builder** that automatically investigates infrastructure incidents by correlating logs, metrics, and runbooks — then takes remediation actions via **Elastic Workflows**.

**Built for the [Elasticsearch Agent Builder Hackathon](https://elasticsearch.devpost.com)**

---

## 🎯 The Problem

IT incidents cost enterprises **$9,000 per minute** of downtime. When an alert fires, engineers spend 30+ minutes just *gathering data* — searching logs across services, checking metrics on different hosts, cross-referencing timestamps — before they can even begin diagnosing.

## 💡 The Solution

IncidentIQ automates the entire investigation phase:

1. **DETECT** — Scans error logs across all services to identify the blast radius
2. **ANALYZE** — Drills into specific error messages and patterns
3. **CORRELATE** — Cross-references infrastructure metrics with error timelines
4. **DIAGNOSE** — Matches symptoms against a runbook knowledge base
5. **REMEDIATE** — Creates a formal incident record via Elastic Workflows

All through natural conversation. Ask "What's going on with our payment service?" and get a structured root cause analysis in under 2 minutes.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                INCIDENTIQ FRONTEND                    │
│          React Operations Command Center              │
└──────────────────────┬──────────────────────────────┘
                       │ Agent Builder REST API
┌──────────────────────▼──────────────────────────────┐
│              ELASTIC AGENT BUILDER                    │
│                                                       │
│  ┌─────────────────────────────────────────────────┐ │
│  │  IncidentIQ Agent (custom instructions)          │ │
│  └─────────────────────────────────────────────────┘ │
│                                                       │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌─────────┐ │
│  │ Search   │ │ Analyze  │ │ Correlate│ │ Search  │ │
│  │ Errors   │ │ Metrics  │ │ Timeline │ │Runbooks │ │
│  │ (ES|QL)  │ │ (ES|QL)  │ │ (ES|QL)  │ │(ES|QL) │ │
│  └──────────┘ └──────────┘ └──────────┘ └─────────┘ │
│  ┌──────────┐ ┌──────────┐                           │
│  │ Error    │ │ Incident │                           │
│  │ Details  │ │ Workflow │                           │
│  │ (ES|QL)  │ │ (YAML)   │                           │
│  └──────────┘ └──────────┘                           │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│              ELASTICSEARCH INDICES                     │
│  app-logs  │  infra-metrics  │  runbooks  │ incidents │
└───────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- An [Elastic Cloud](https://cloud.elastic.co) account (free trial works)

### Step 1: Create Elastic Cloud Serverless Project

1. Go to [cloud.elastic.co](https://cloud.elastic.co)
2. Create a new **Elasticsearch Serverless** project
3. Copy your **Elasticsearch URL** and create an **API key**
4. Verify **Agent Builder** is available (Agents in left nav)
5. Enable **Elastic Workflows** in Stack Management → Advanced Settings

### Step 2: Configure Environment

```bash
cp .env.example .env
# Edit .env with your Elasticsearch URL and API key
```

### Step 3: Set Up Data & Indices

```bash
pip install requests python-dotenv
python scripts/01_create_indices.py
python scripts/02_load_runbooks.py
python scripts/03_generate_incident_data.py
```

### Step 4: Create Agent & Tools

```bash
python scripts/04_create_tools.py
python scripts/05_create_agent.py
```

Or follow the manual setup in `configs/` to create via Kibana UI.

### Step 5: Create Workflow

Import `configs/incident-workflow.yaml` in Kibana → Workflows

### Step 6: Launch Frontend

```bash
cd frontend
npm install
npm run dev
```

### Step 7: Try It!

Open the frontend and type:
> "We're getting customer complaints about failed payments. Investigate what's happening."

Watch IncidentIQ work through its investigation protocol.

---

## 📁 Project Structure

```
incidentiq/
├── README.md
├── .env.example
├── scripts/
│   ├── 01_create_indices.py      # Create ES indices
│   ├── 02_load_runbooks.py       # Load runbook knowledge base
│   ├── 03_generate_incident_data.py  # Generate realistic incident data
│   ├── 04_create_tools.py        # Create Agent Builder tools via API
│   └── 05_create_agent.py        # Create the IncidentIQ agent via API
├── configs/
│   ├── agent-instructions.md     # Agent system prompt
│   ├── tools.json                # Tool definitions
│   └── incident-workflow.yaml    # Elastic Workflow definition
├── frontend/
│   └── src/
│       ├── App.jsx               # Main application
│       └── ...
└── docs/
    └── architecture.md           # Detailed architecture notes
```

---

## 🛠️ Built With

- **Elastic Agent Builder** — Agent orchestration, custom instructions, tool management
- **ES|QL** — 5 custom tools for targeted log/metric analysis
- **Elastic Workflows** — Automated incident documentation (tech preview)
- **Elasticsearch Serverless** — Data storage and hybrid search
- **React** — Operations command center frontend
- **Python** — Data generation and setup scripts

---

## 📊 Demo Scenario

The included synthetic data models a **database connection pool exhaustion** incident:

1. **Normal operations** — 2 hours of healthy logs and metrics
2. **Warning signs** — `payment-service` connection pool warnings, rising latency
3. **Active incident** — Connection timeouts, HTTP 500s, `db-primary-01` CPU at 95%
4. **Cascading failures** — `order-service`, `inventory-service` start failing
5. **Resolution** — Agent identifies root cause, references runbook, creates incident record

---

## 📜 License

MIT
