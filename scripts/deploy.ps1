[CmdletBinding()]
param(
    [ValidateRange(1, 65535)]
    [int]$Port = 8000,
    [switch]$RegenerateToken,
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "Docker CLI was not found. Install and start Docker Desktop first."
}
docker info *> $null
if ($LASTEXITCODE -ne 0) {
    throw "Docker Engine is not available. Start Docker Desktop and retry."
}
docker compose version *> $null
if ($LASTEXITCODE -ne 0) {
    throw "Docker Compose v2 is required. Update Docker Desktop."
}
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python is required to generate a strong API token."
}

$token = $null
if ((Test-Path ".env") -and -not $RegenerateToken) {
    $line = Get-Content ".env" | Where-Object { $_ -match "^QCORE_API_TOKEN=" } | Select-Object -First 1
    if ($line) {
        $candidate = $line.Substring("QCORE_API_TOKEN=".Length)
        if ($candidate.Length -ge 32) {
            $token = $candidate
        }
    }
}

if (-not $token) {
    $token = (python -c "import secrets; print(secrets.token_urlsafe(48))").Trim()
    if ($LASTEXITCODE -ne 0 -or $token.Length -lt 32) {
        throw "Could not generate a valid API token."
    }
}

$envLines = @(
    "QCORE_API_TOKEN=$token",
    "QCORE_PORT=$Port",
    "QCORE_ALLOWED_HOSTS=127.0.0.1,localhost",
    "QCORE_MAX_CONCURRENT_JOBS=1"
)
Set-Content -Path ".env" -Value $envLines -Encoding ascii

Write-Host "Building and starting QCORE Research Workbench..." -ForegroundColor Cyan
docker compose up --build --detach
if ($LASTEXITCODE -ne 0) {
    docker compose logs --tail 100 qcore
    throw "Docker Compose failed to start QCORE."
}

$url = "http://127.0.0.1:$Port"
$healthy = $false
for ($attempt = 1; $attempt -le 30; $attempt++) {
    try {
        $health = Invoke-RestMethod -Uri "$url/api/v1/health" -TimeoutSec 3
        if ($health.status -eq "ok") {
            $healthy = $true
            break
        }
    }
    catch {
        Start-Sleep -Seconds 2
    }
}

if (-not $healthy) {
    docker compose ps
    docker compose logs --tail 100 qcore
    throw "QCORE did not become healthy. Inspect the logs above."
}

Write-Host ""
Write-Host "QCORE is healthy at $url" -ForegroundColor Green
Write-Host "API docs: $url/api/docs"
Write-Host "Access token (paste this into the browser access panel):" -ForegroundColor Yellow
Write-Host $token -ForegroundColor Yellow
Write-Host ""
Write-Host "The token is also stored in the local .env file. Do not commit that file."
if (-not $NoBrowser) {
    Start-Process $url
}
