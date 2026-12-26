# QCORE progress

## Current status

**QCORE 0.3.0 browser application implementation is on the development branch; latest-head CI and container build are pending.**

## Completed in 0.3 application layer

- Added optional FastAPI and Uvicorn dependencies; core solver dependencies remain unchanged.
- Added a responsive browser workbench with QUBO editing, validation, exact/annealing/QAOA runs, QAOA finite-shot sampling, benchmarking, Ising conversion, and result inspection.
- Added versioned API endpoints, request limits, strict duplicate-key and non-standard numeric rejection, and bearer-token checks for non-loopback deployments.
- Added SQLite experiment records with SHA-256 problem fingerprints, full input/configuration/result snapshots, environment versions, pagination, filters, and record export.
- Added schema migration support and precomputed summaries for efficient experiment-library paging.
- Added Dockerfile, loopback-only Compose deployment, persistent data volume, resource ceilings, non-root/read-only container defaults, and health checks.
- Added Windows PowerShell deploy and backup helpers, including token generation, container health verification, online SQLite backup, and SHA-256 checksum output.
- Added HTTP Host allowlisting and a bounded concurrent CPU-heavy job semaphore with retryable HTTP 429 responses.
- Extended CI to validate Compose configuration and exercise the live Docker container's health, browser assets, and authenticated API.
- Added API, app user, deployment, security, and operations documentation.
- Added app API tests covering persistence, export, authorization, invalid input, request limits, sampling, and benchmarking.

## 0.2 verification history

- GitHub Actions run [51908989138](https://github.com/ATULPANDEYIITR/QCORE_Quantum_Classical_Optimization_Research_Environment/actions/runs/51908989138) passed on Python 3.10, 3.11, 3.12, and 3.13 after the previous sparse-evaluation and JSON-input changes. Each version reported 42 passed, with lint, build, CLI validation, and advanced example successful.
- The older main-branch run #16 failed at Ruff before running tests. Its history remains recorded below.

## Completed in 0.2

- Verified main and created backup-before-advanced-0-2 at the stable 0.1.x commit.
- Added exact QUBO-to-Ising and Ising-to-QUBO transformations with explicit constant offsets.
- Added weighted MaxCut and number-partitioning QUBO builders.
- Added exact-cardinality penalty composition for selected named variables.
- Added integer knapsack encoding with binary slack variables and a default penalty that dominates unit integer-weight violations under documented input assumptions.
- Added reproducible finite-shot sampling from the full QAOA statevector distribution.
- Added repeated-seed benchmarking for simulated annealing and optional QAOA, including exact references when feasible, gaps, aggregate energy statistics, measured runtimes, Python version, and platform.
- Added CLI commands: convert, sample, and benchmark.
- Added formulation, conversion, measurement, benchmark, and CLI regression tests.
- Updated project version metadata and changelog to 0.2.0.
- Rewrote README and updated architecture/methodology documentation.
- Added examples/advanced_experiments.py and a dedicated CI smoke-test step.
- Restored the Iterable typing import used by the MaxCut builder signature during final source review.
- Kept runtime dependencies limited to the Python standard library.

## Key 0.2 commits

- eda7257 — Ising transforms and combinatorial QUBO builders.
- 4f92daf — QAOA measurement sampling and experiment benchmarks.
- a5cd8fc — advanced public API and CLI commands; package version 0.2.0.
- 90e0972 — advanced README and research methodology documentation.
- 5d043b1 — advanced experiment script and CI smoke test.
- 660ca52 — restore MaxCut Iterable type annotation import.

## Verification state

- Stable 0.1.x CI passed Python 3.10–3.13 before the 0.2 development cycle.
- The 0.2 sparse evaluation/input hardening CI run 51908989138 passed all four Python versions with 42 tests each.
- The latest 0.3 application branch head still requires CI and Docker image build verification; no current 0.3 pass is claimed yet.
- The local environment cannot resolve GitHub for cloning. GitHub Actions is the execution path for the clean-checkout tests, package builds, and Docker image build.

## Research caveats

- QAOA remains a classical statevector simulation and finite-shot pseudorandom sampling from its distribution.
- QAOA and exact enumeration are exponential and have explicit size limits.
- Formulation builders omit constants in some objectives; docs specify how to restore them.
- Custom cardinality penalty sizes require problem-specific analysis.
- Benchmark runtimes vary by machine and are not a general performance claim.

## Remaining

- [ ] Verify the final application CI matrix and Docker image build.
- [ ] Test Compose startup, browser access, SQLite persistence, and backup/restore on a clean Docker host.
- [ ] Provision public hosting, TLS, managed storage, and per-user access only as a separate approved deployment scope.
