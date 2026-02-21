# Run all IncidentIQ setup scripts (01 -> 05) and optionally sync frontend env.
# Usage: from project root: .\scripts\run-all.ps1
#        with frontend env sync: .\scripts\run-all.ps1 -SyncFrontendEnv
param([switch]$SyncFrontendEnv)
$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $root

if ($SyncFrontendEnv) {
    & (Join-Path $PSScriptRoot "sync-frontend-env.ps1")
    Write-Host ""
}

$scripts = @(
    "01_create_indices.py",
    "02_load_runbooks.py",
    "03_generate_incident_data.py",
    "04_create_tools.py",
    "05_create_agent.py"
)
foreach ($s in $scripts) {
    Write-Host "Running $s ..."
    python (Join-Path $PSScriptRoot $s)
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    Write-Host ""
}
Write-Host "Done. Start frontend: cd frontend; npm run dev"
