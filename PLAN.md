# QCORE development plan

## Current development release

QCORE 0.3.0 adds an optional local browser workbench and persistence layer while retaining the dependency-free QUBO solver core.

## 0.3 application definition of done

- [x] Preserve the QUBO solver API and keep web dependencies optional.
- [x] Add responsive browser problem editor, model validation, solver selection, result viewer, QAOA finite-shot sampling, and benchmark controls.
- [x] Add versioned FastAPI endpoints for validation, solve, conversion, sampling, benchmarking, and experiment management.
- [x] Persist immutable experiment inputs, configuration, result, hash, and environment versions in SQLite.
- [x] Add pagination, method filtering, record inspection, reload-to-lab, and JSON export.
- [x] Enforce local-first binds, bearer-token requirements for non-loopback access, strict JSON parsing, and bounded request/solver settings.
- [x] Add Dockerfile, loopback-only Compose configuration, persistent volume, health checks, resource ceilings, and hardened container defaults.
- [x] Add Windows PowerShell deployment and online SQLite backup helpers.
- [x] Enforce Host allowlisting and a bounded concurrent solver-job semaphore.
- [x] Add CI checks for Compose configuration and live container HTTP/API smoke tests.
- [x] Document user workflows, API, configuration, security, backup, and deployment.
- [ ] Pass latest Python 3.10–3.13 CI, Compose validation, and live Docker runtime smoke test on the final branch head.
- [ ] Review the container deployment on a clean machine with Docker Desktop or Docker Engine.
- [ ] Decide separately whether to provision a hosted environment, domain, TLS, managed database, and per-user authentication.

## 0.2 definition of done

- [x] Preserve the stable 0.1.x state on a dedicated backup branch.
- [x] Implement QUBO-to-Ising and Ising-to-QUBO transformations with explicit constant offsets.
- [x] Add weighted MaxCut, number partitioning, exact-cardinality penalties, and integer knapsack with binary slack variables.
- [x] Add reproducible finite-shot QAOA sampling with counts, empirical probabilities, sample energy, and theoretical expected energy.
- [x] Add repeated-seed benchmarking with optional QAOA runs, measured runtimes, exact references where feasible, and optimality-gap summaries.
- [x] Expose the advanced operations through the Python API and CLI.
- [x] Add regression tests for conversions, problem builders, sampling, benchmarking, and CLI paths.
- [x] Update README, architecture, methodology, changelog, and an end-to-end advanced workflow example.
- [x] Confirm Python 3.10–3.13 CI after the sparse evaluation and input hardening changes. Run 51908989138 passed all four jobs with 42 tests per version; application changes are tested by the 0.3 workflow.

## Delivered milestones

1. **Preserve stable baseline** — complete. Branch backup-before-advanced-0-2 points to the complete 0.1.x release commit.
2. **Mathematical model layer** — complete. Implemented Ising conversion and four problem formulation helpers.
3. **Experiment layer** — complete. Implemented finite-shot sampling and seeded multi-run benchmarking.
4. **Developer workflow** — complete. Added CLI subcommands convert, sample, and benchmark, plus a scripted advanced example.
5. **Documentation and CI** — 0.2 documentation complete; sparse evaluation and strict-input CI passed on Python 3.10–3.13.

## Research integrity and limits

- All optimizers minimize the existing QUBO convention.
- QUBO/Ising transformations carry explicit constant offsets because QUBO has no constant-term field.
- Number partitioning and cardinality penalties omit additive constants; docs state how to restore them.
- Knapsack uses non-negative integer weights/capacity and non-negative finite values. The default penalty exceeds total item value and dominates a unit integer-weight violation under those assumptions.
- Custom cardinality penalties are not universally safe; callers must choose a value appropriate to their base objective.
- QAOA sampling is drawn from a classical statevector. It is not a noisy-device model or hardware execution.
- Benchmark times are measured observations, not general performance claims; seed, Python version, platform, and configuration are recorded.
- The core QUBO solver has no third-party runtime dependencies. The optional browser app uses FastAPI and Uvicorn. No public hosted service, cloud credentials, paid infrastructure, or license changes are introduced.

## Verification record

- Stable 0.1.x baseline: commit `5f75d8f0af82499c2229d2187025ecb2dd509dda`.
- Stable 0.1.x backup: `backup-before-advanced-0-2`, verified at the stable commit above.
- 0.2 source commit: `660ca5214d030ec67f0f7b0d2b51ee21da08c6f8`.
- Sparse evaluation/input hardening workflow: [run 51908989138](https://github.com/ATULPANDEYIITR/QCORE_Quantum_Classical_Optimization_Research_Environment/actions/runs/51908989138), all four Python versions successful with 42 tests each.


## Current 0.3 verification

- Application and Docker implementation is on `engineering/sparse-flips-and-safe-input`.
- CI and Docker build are pending for the latest branch head. No application test or Docker build pass is claimed until that workflow completes.
- Hosted/public deployment is intentionally not claimed; the delivered deployment is local-first Docker Compose with a persistent SQLite volume.
