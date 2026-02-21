# IncidentIQ — Next Steps

Follow these in order.

---

## 1. Import the workflow in Kibana

The workflow lets the agent create formal incident records after an investigation.

1. Open **Kibana**: use the URL from your `.env` (e.g. `https://my-deployment-9ccb33.kb.us-central1.gcp.cloud.es.io`).
2. In the left sidebar, go to **Workflows** (under Stack Management or the main menu, depending on your deployment).
3. Click **Create workflow** (or **Import** if available).
4. Open `configs/incident-workflow.yaml` from this project and paste its contents into the workflow editor, or use **Import from YAML** and select the file.
5. Save the workflow (e.g. name: `incident-response-workflow`).
6. **Attach it to the agent** (if your UI supports it):
   - Go to **Agents** → **IncidentIQ** → **Edit** (or **Manage tools**).
   - Add a **Workflow** tool and select `incident-response-workflow` so the agent can create incident records when it finishes an investigation.

If Workflows are not available in your project, you can skip this step; the agent will still run investigations using the ES|QL tools.

---

## 2. Try the agent in Kibana

1. In Kibana, go to **Agents** (or **Agent Builder** → **Agents**).
2. In the agent dropdown, select **IncidentIQ**.
3. In the chat input, type:
   ```
   Investigate — we're getting customer complaints about failed payments.
   ```
4. Send the message. The agent will use the tools to search logs, check metrics, and runbooks, then summarize findings and root cause.

You can also try:
- *"Which services have errors in the last hour?"*
- *"What's going on with db-primary-01?"*

---

## 3. Run the frontend (optional)

The frontend is a React app that talks to the same IncidentIQ agent via the Kibana API.

1. **Configure the frontend** (one-time):
   - In the project root, copy `.env` so the frontend can use the same URLs and key, or create `frontend/.env` with:
     ```
     VITE_KIBANA_URL=https://my-deployment-9ccb33.kb.us-central1.gcp.cloud.es.io
     VITE_API_KEY=your-elasticsearch-api-key-here
     ```
   - Use the same Kibana URL and API key as in the project root `.env` (the Elasticsearch API key from Kibana → Stack Management → API Keys).

2. **Install and run** (from the project root):
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
3. Open the URL shown in the terminal (e.g. `http://localhost:5173`) and use the chat to run the same investigations as in Kibana.

---

## Quick reference

| Step            | Where              | Action |
|-----------------|--------------------|--------|
| Import workflow | Kibana → Workflows | Import `configs/incident-workflow.yaml`, then attach to IncidentIQ if available. |
| Try the agent   | Kibana → Agents    | Select IncidentIQ, ask: *"Investigate — we're getting customer complaints about failed payments."* |
| Run frontend    | Terminal           | `cd frontend && npm install && npm run dev` (after setting `frontend/.env`). |
