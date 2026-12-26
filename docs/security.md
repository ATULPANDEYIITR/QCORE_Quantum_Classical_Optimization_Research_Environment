# QCORE Application Security Notes

## Security boundaries

- The supported default is a local-only service bound to loopback.
- An explicit HTTP Host allowlist blocks unexpected host headers and common DNS-rebinding patterns; configure `QCORE_ALLOWED_HOSTS` for a controlled reverse-proxy hostname.
- Non-loopback server binds require a `QCORE_API_TOKEN` with at least 32 characters.
- Protected API and OpenAPI endpoints accept a bearer token using constant-time comparison.
- The token is not written to the experiment database or included in URL parameters.
- The UI keeps a token in browser session storage only.
- JSON bodies are streamed with a hard request-size cap and parsed with duplicate-key and NaN/Infinity rejection; normalized problem JSON is also limited to 5 MiB.
- Solver requests enforce server-side bounds for exact enumeration, QAOA statevectors, finite-shot sampling, and benchmarks. Benchmark QAOA limits are lower than direct solver limits to bound the combined repeated workload. A process-level semaphore caps concurrent CPU-heavy jobs and returns HTTP 429 instead of accepting an unbounded work queue.
- Browser responses include content-type, frame, referrer, permissions, and content-security headers.
- The Docker image runs as a non-root user, drops Linux capabilities, disallows privilege escalation, and uses a read-only root filesystem.
- SQLite uses parameterized statements, WAL mode, busy timeout, and private file permissions where supported.

## Limitations

The bearer token is a shared access secret, not a user identity system. There are no user accounts, roles, per-user quotas, audit identities, multi-tenant isolation, or session revocation. Do not expose the app as an unrestricted public service.

The application does not terminate HTTPS. Any remote deployment must use a trusted TLS reverse proxy and restrictive network controls. The standard Compose file publishes only to 127.0.0.1.

QUBO problems are untrusted inputs. The API uses the same model validation as the Python package and bounded solver parameters. CPU-intensive jobs execute synchronously in FastAPI's worker thread pool; deploy only for a small, trusted operator workload.

## Data handling

Problem documents, configurations, and result JSON are stored locally in SQLite. They may contain research data. Protect the database and backups. Deleting an experiment removes its database row but does not securely overwrite historical filesystem blocks or backups.

Report security issues privately to the repository maintainer. Do not post credentials, tokens, or private experiment data in public issues.
