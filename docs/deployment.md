# QCORE Application Deployment

## Supported deployment model

QCORE 0.3 provides a Dockerized, local-first browser application. The supported default deployment publishes the container only on the host loopback interface and stores experiment history in a persistent Docker volume.

This is a single-instance SQLite application. Do not horizontally scale multiple application containers against the same SQLite file. A public multi-user hosted service, managed database, TLS termination, account management, and cloud backup are not included in this release.

## Docker Compose on Windows PowerShell

Install Docker Desktop with Docker Compose v2. From the repository root, run the deployment helper:

```powershell
.\scripts\deploy.ps1
```

The script checks Docker Engine and Compose, generates a 48-byte URL-safe API token, writes the ignored local `.env` file, builds and starts the container, checks the health endpoint, prints the token, and opens the browser. Paste the printed token into the browser access panel.

Use `-Port 8080` to select another host port, `-RegenerateToken` to rotate the shared API token, or `-NoBrowser` to avoid opening a browser window.

The equivalent manual deployment is:

```powershell
Copy-Item .env.example .env
$token = python -c "import secrets; print(secrets.token_urlsafe(48))"
@("QCORE_API_TOKEN=$token", "QCORE_PORT=8000", "QCORE_ALLOWED_HOSTS=127.0.0.1,localhost", "QCORE_MAX_CONCURRENT_JOBS=1") | Set-Content -Encoding ascii .env
docker compose up --build -d
docker compose ps
docker compose logs --tail 100 qcore
```

The application is available at http://127.0.0.1:8000.

Stop the app:

```powershell
docker compose down
```

The persistent `qcore-data` volume is retained by `docker compose down`. Do not use `docker compose down -v` unless permanent deletion of all experiment records is intended.

## Local Python deployment

```powershell
python -m pip install -e ".[app]"
$env:QCORE_API_TOKEN = python -c "import secrets; print(secrets.token_urlsafe(48))"
qcore serve --host 127.0.0.1 --port 8000
```

The default database is `~/.qcore/experiments.sqlite3`. Override it with `QCORE_DATABASE`.

## Configuration reference

| Variable | Default | Purpose |
|---|---|---|
| `QCORE_HOST` | `127.0.0.1` | Bind address used by `qcore serve` |
| `QCORE_PORT` | `8000` | Listening port |
| `QCORE_DATABASE` | `~/.qcore/experiments.sqlite3` | SQLite database location |
| `QCORE_API_TOKEN` | Unset | Optional bearer token; mandatory for non-loopback binds |
| `QCORE_ALLOWED_HOSTS` | `127.0.0.1,localhost,[::1]` | Comma-separated HTTP Host allowlist |
| `QCORE_MAX_CONCURRENT_JOBS` | `1` | Active CPU-heavy solver jobs, from 1 to 4 |

The Docker image binds inside the container on `0.0.0.0`, but Compose publishes it on `127.0.0.1` only and requires an API token. The default container configuration limits the service to one active solver job and caps container resources at two CPUs and 2 GiB of memory.

## Operations

### Health

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health
docker compose ps
```

A healthy response reports `status: ok` and `storage: sqlite`.

### Logs

```powershell
docker compose logs --follow qcore
```

### Backup

Create a consistent SQLite backup using the PowerShell helper:

```powershell
.\scripts\backup.ps1
```

The script writes a timestamped database file under `backups\` and prints its SHA-256 checksum. For manual operation, SQLite's online backup API can also be used:

```powershell
docker compose exec -T qcore python -c "import sqlite3; source=sqlite3.connect('/data/qcore.sqlite3'); target=sqlite3.connect('/tmp/qcore-backup.sqlite3'); source.backup(target); target.close(); source.close()"
docker cp qcore-workbench:/tmp/qcore-backup.sqlite3 .\qcore-backup.sqlite3
```

Copy the backup to protected storage and test restores periodically. A Docker volume is persistent storage, not an independent backup.

### Restore

Stop the service before replacing the database file. Preserve a copy of the current database, copy the validated backup into the mounted data volume, and restart the service. Never replace a live SQLite database by copying only the main database file while WAL writes are active.

## Network exposure

The standard Compose file binds only to host loopback. Do not change the port mapping to `0.0.0.0` on an untrusted network.

For a controlled remote deployment, set a long random `QCORE_API_TOKEN`, set `QCORE_ALLOWED_HOSTS` to the exact public hostname and any reverse-proxy health-check host, terminate HTTPS at a trusted reverse proxy, restrict inbound firewall access, use private persistent storage, and configure external backups and monitoring. The token is a shared bearer credential, not per-user authentication or role-based access control. Do not treat this configuration as a multi-tenant public service.

## Build the image manually

```powershell
docker build -t qcore-workbench:0.3.0 .
```
