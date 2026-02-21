#!/bin/bash
# IncidentIQ — One-command setup
# Run this after configuring .env with your Elastic Cloud credentials

set -e

echo "🚨 IncidentIQ Setup"
echo "==================="
echo ""

# Check .env
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "   Copy .env.example to .env and add your Elastic Cloud credentials"
    echo "   cp .env.example .env"
    exit 1
fi

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not found"
    exit 1
fi

# Install Python deps
echo "📦 Installing Python dependencies..."
pip install requests python-dotenv --quiet 2>/dev/null || pip install requests python-dotenv --quiet --break-system-packages

echo ""
echo "Step 1/5: Creating Elasticsearch indices..."
python3 scripts/01_create_indices.py
echo ""

echo "Step 2/5: Loading runbook knowledge base..."
python3 scripts/02_load_runbooks.py
echo ""

echo "Step 3/5: Generating synthetic incident data..."
python3 scripts/03_generate_incident_data.py
echo ""

echo "Step 4/5: Creating Agent Builder tools..."
python3 scripts/04_create_tools.py
echo ""

echo "Step 5/5: Creating IncidentIQ agent..."
python3 scripts/05_create_agent.py
echo ""

echo "=========================================="
echo "🎉 IncidentIQ setup complete!"
echo ""
echo "Next steps:"
echo "  1. Import configs/incident-workflow.yaml in Kibana → Workflows"
echo "  2. Add the workflow as a tool to the IncidentIQ agent"
echo "  3. Go to Kibana → Agents → Select IncidentIQ"
echo '  4. Type: "Investigate — we'\''re getting payment failures"'
echo ""
echo "For the custom frontend:"
echo "  cd frontend && npm install && npm run dev"
echo "=========================================="
