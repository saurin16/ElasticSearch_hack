# Sync frontend/.env from project root .env (VITE_KIBANA_URL, VITE_API_KEY)
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$envPath = Join-Path $root ".env"
$frontEnvPath = Join-Path (Join-Path $root "frontend") ".env"

if (-not (Test-Path $envPath)) {
    Write-Host "[FAIL] Root .env not found at $envPath"
    exit 1
}

$content = Get-Content $envPath -Raw
$kibana = if ($content -match 'KIBANA_URL=(.+)') { $Matches[1].Trim() } else { "" }
$api   = if ($content -match 'API_KEY=(.+)')    { $Matches[1].Trim() } else { "" }

if (-not $kibana -or -not $api) {
    Write-Host "[FAIL] Could not find KIBANA_URL and API_KEY in root .env"
    exit 1
}

$frontDir = Join-Path $root "frontend"
if (-not (Test-Path $frontDir)) { New-Item -ItemType Directory -Path $frontDir -Force | Out-Null }
"VITE_KIBANA_URL=$kibana`nVITE_API_KEY=$api" | Set-Content -Path $frontEnvPath -Encoding utf8 -NoNewline
Write-Host "[OK] Wrote frontend/.env from root .env"
