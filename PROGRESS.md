# QCORE progress

## Current status

**0.2 advanced research development in progress.**

## Completed for this cycle

- Verified the current main branch at 5f75d8f0af82499c2229d2187025ecb2dd509dda.
- Rechecked the repository owner/push access and prior successful four-version CI.
- Created backup-before-advanced-0-2 at the stable 0.1.x starting commit.
- Inspected QUBO model, QAOA simulator, current classical solvers, result schemas, CLI, packaging, tests, README, and methodology.

## Planned work

- [ ] Add QUBO/Ising conversion with explicit energy offsets.
- [ ] Add weighted MaxCut, number partitioning, cardinality penalty, and integer knapsack builders.
- [ ] Add deterministic finite-shot QAOA measurement sampling.
- [ ] Add repeated-seed solver benchmarking with exact references where feasible.
- [ ] Extend CLI, examples, tests, and research documentation.
- [ ] Run final Python 3.10–3.13 CI and update the plan.

## Research constraints

- Keep QAOA outputs clearly labeled as classical statevector simulation.
- Keep runtime dependencies in the Python standard library.
- Make penalty assumptions, omitted constants, seeds, solver configurations, and performance measurements explicit.
- Preserve the 0.1.x branch unchanged on backup-before-advanced-0-2.
