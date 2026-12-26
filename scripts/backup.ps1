[CmdletBinding()]
param(
    [string]$OutputDirectory = ".\backups"
)

$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "Docker CLI was not found."
}
docker compose ps --status running --quiet qcore *> $null
if ($LASTEXITCODE -ne 0) {
    throw "QCORE container is not running. Start it with .\scripts\deploy.ps1."
}

New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$containerPath = "/tmp/qcore-backup-$stamp.sqlite3"
$localPath = Join-Path $OutputDirectory "qcore-$stamp.sqlite3"

$backupCommand = "import sqlite3; source=sqlite3.connect('/data/qcore.sqlite3'); target=sqlite3.connect('$containerPath'); source.backup(target); target.close(); source.close()"
docker compose exec -T qcore python -c $backupCommand
if ($LASTEXITCODE -ne 0) {
    throw "SQLite online backup failed."
}

docker cp "qcore-workbench:$containerPath" $localPath
if ($LASTEXITCODE -ne 0) {
    throw "Could not copy the database backup from the container."
}

docker compose exec -T qcore python -c "from pathlib import Path; Path('$containerPath').unlink(missing_ok=True)"
if ($LASTEXITCODE -ne 0) {
    Write-Warning "The temporary container backup could not be removed."
}

$hash = Get-FileHash -Algorithm SHA256 -Path $localPath
Write-Host "Backup created: $localPath" -ForegroundColor Green
Write-Host "SHA-256: $($hash.Hash)"
