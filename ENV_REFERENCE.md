# Environment variables

## Root `.env` (required for scripts)

Edit **`incidentiq/.env`** with your Elastic Cloud values:

```env
ELASTICSEARCH_URL=https://YOUR-DEPLOYMENT.es.REGION.PROVIDER.cloud.es.io
KIBANA_URL=https://YOUR-DEPLOYMENT.kb.REGION.PROVIDER.cloud.es.io
API_KEY=your-elasticsearch-api-key
```

- **ELASTICSEARCH_URL** — From Elastic Cloud: deployment → Elasticsearch endpoint  
- **KIBANA_URL** — From Elastic Cloud: deployment → Kibana URL  
- **API_KEY** — Create in Kibana: **Stack Management** → **API Keys** → Create. Use the **encoded** value (base64). Not the Cloud org API key.

No quotes, no spaces around `=`.

---

## Frontend `frontend/.env`

The frontend uses the same Kibana URL and API key. After you change the root `.env`, either:

1. **Sync from root** (run from project root):
   ```powershell
   .\scripts\sync-frontend-env.ps1
   ```
2. **Or** create/edit **`frontend/.env`** manually with `VITE_KIBANA_URL` and `VITE_API_KEY` (same values as in root `.env`).

---

## Update envs and run the project again

1. **Edit** `incidentiq/.env` with your new `ELASTICSEARCH_URL`, `KIBANA_URL`, and `API_KEY`. Save the file.
2. **Sync frontend env** (so the React app uses the same credentials):
   ```powershell
   cd incidentiq
   .\scripts\sync-frontend-env.ps1
   ```
3. **Re-run all setup scripts** (creates indices, load runbooks, generate data, create tools, create agent):
   ```powershell
   .\scripts\run-all.ps1
   ```
   Or sync frontend env and run in one go:
   ```powershell
   .\scripts\run-all.ps1 -SyncFrontendEnv
   ```
4. **Start the frontend** (if you use it):
   ```powershell
   cd frontend
   npm run dev
   ```
   Then open http://localhost:5173
