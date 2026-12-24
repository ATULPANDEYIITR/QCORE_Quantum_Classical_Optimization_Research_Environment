# Changelog

All notable changes to QCORE are recorded here.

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
