# QCORE progress

## Current status

**0.2.0 advanced research implementation is on main. The latest recorded Actions run (#16, 2026-12-24) failed during Ruff linting in all four Python versions; test, build, and CLI steps were skipped.**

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

- Stable 0.1.x CI passed Python 3.10–3.13 before this development cycle.
- New 0.2 test files cover Ising energy equivalence across every assignment of a small model, known MaxCut/partition/knapsack optima, cardinality, seeded sampling, benchmark references, and all added CLI commands.
- Final 0.2 Actions run 51502839930 targets commit 660ca5214d030ec67f0f7b0d2b51ee21da08c6f8.
- Latest main Actions run 51502963657 targets commit 237e0fd11f0d9bd52686b61eab1d71a4390f2323 and fails at Ruff linting (six E501 findings in src/qcore/ising.py and one I001 import-order finding in tests/test_formulations.py). All four Python matrix jobs stop before tests, build, or CLI smoke checks. No 0.2 test or CI pass is claimed.
- The local container does not have Ruff installed and DNS restrictions previously prevented package-index access, so GitHub Actions is the verification path for Ruff, packaging, and clean-checkout tests.

## Research caveats

- QAOA remains a classical statevector simulation and finite-shot pseudorandom sampling from its distribution.
- QAOA and exact enumeration are exponential and have explicit size limits.
- Formulation builders omit constants in some objectives; docs specify how to restore them.
- Custom cardinality penalty sizes require problem-specific analysis.
- Benchmark runtimes vary by machine and are not a general performance claim.

## Remaining

- [ ] Verify all jobs in the final Python 3.10–3.13 Actions run.
- [ ] Fix any lint, test, build, or advanced-example failures found by that run.
- [ ] Refresh this file and PLAN.md after CI reaches a terminal result.
