# Changelog

All notable changes to QCORE are recorded here.

## [0.3.0] - 2026-12-26

### Added

- Optional FastAPI application layer with a responsive browser-based QUBO research workbench.
- Versioned APIs for validation, exact solving, simulated annealing, QAOA statevector optimization, finite-shot sampling, Ising conversion, benchmarking, and experiment management.
- SQLite experiment registry with canonical QUBO documents, SHA-256 fingerprints, solver configuration, full result payloads, environment metadata, pagination, filtering, and JSON export.
- Browser experiment library with record inspection, reload-to-lab, and full JSON download.
- Optional bearer-token authentication for protected API routes, HTTP Host allowlisting, and enforced non-loopback bind policy.
- A configurable semaphore for CPU-heavy solver jobs, returning HTTP 429 when the local workload limit is reached.
- Windows PowerShell deployment and SQLite online-backup helpers with generated tokens, health verification, and SHA-256 backup checksums.
- Dockerfile, loopback-only Docker Compose deployment, persistent data volume, container health check, resource ceilings, and non-root/read-only container hardening.
- CI validation for Compose configuration plus a live Docker container HTTP, asset, health, and authenticated API smoke test.
- App user, API, deployment, and security documentation plus API persistence, authorization, parsing, and boundary tests.

### Changed

- Index QUBO terms by variable so simulated-annealing flip deltas visit only incident terms.
- Bound JSON reads to 5 MiB and reject duplicate object keys, invalid UTF-8, and non-standard numeric constants in CLI and API inputs.
- Normalize oversized numeric input failures as QCORE validation errors.
- Store compact experiment summaries separately so library pagination does not load full result payloads.
- Correct the 0.2.x Ruff violations that blocked the previous main-branch CI run.
- Keep FastAPI and Uvicorn in an optional `app` extra; the core solver remains dependency-free.

### Research and deployment boundaries

- QAOA remains an ideal classical statevector simulation; physical quantum execution and quantum advantage are not claimed.
- The supported deployment is a single-instance, local-first SQLite application. It is not a multi-tenant public service and has no per-user accounts or role-based access control.
- No public hosted URL or cloud deployment is claimed.

## [0.2.0] - 2026-12-24

### Added

- Exact QUBO-to-Ising and Ising-to-QUBO transformations with explicit constant offsets.
- Weighted MaxCut, number partitioning, cardinality-penalty, and integer-knapsack QUBO builders.
- Seeded finite-shot sampling from QAOA statevector probabilities.
- Repeated-seed solver benchmarking with optional QAOA runs, exact reference gaps, runtime statistics, and environment metadata.
- CLI commands for Ising conversion, QAOA measurement sampling, and solver benchmarking.
- Formulation, conversion, sampling, benchmark, and CLI regression tests.

### Research notes

- QAOA remains a classical statevector simulation; no quantum hardware, device noise, or quantum advantage claim is introduced.
- Formulation builders document omitted additive constants and the conditions behind penalty dominance.
- Benchmark elapsed times are measured observations and are machine-specific.

## [0.1.0] - 2026-12-24

### Added

- Validated named-variable QUBO model with JSON serialization and objective evaluation.
- Deterministic exhaustive solver for small-instance reference results.
- Seeded simulated annealing with a geometric cooling schedule.
- Dependency-free QAOA statevector simulator and seeded parameter-search baseline.
- JSON command-line interface, triangle MaxCut example, and automated model/solver/CLI tests.
- Python packaging metadata and GitHub Actions quality workflow for Python 3.10–3.13.
- Architecture, methodology, security, and project operation documentation.

### Notes

- QAOA execution is a classical statevector simulation only; no quantum hardware integration or quantum advantage claim is included.
- Runtime dependencies are limited to the Python standard library.
