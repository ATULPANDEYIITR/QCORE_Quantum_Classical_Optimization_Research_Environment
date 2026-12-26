# Changelog

All notable changes to QCORE are recorded here.

## [Unreleased]

### Changed

- Index QUBO terms by variable so simulated-annealing flip deltas visit only incident terms.
- Bound JSON reads to 5 MiB and reject duplicate object keys, invalid UTF-8, and non-standard numeric constants.
- Normalize oversized numeric input failures as QCORE validation errors and add sparse-model and parser regressions.
- Fix Ruff violations that blocked the 0.2.0 CI verification run.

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
