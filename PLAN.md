# QCORE development plan

## Current release

QCORE 0.1.x provides a validated QUBO model, exact enumeration, seeded simulated annealing, a classical QAOA statevector simulator, a JSON CLI, and Python 3.10–3.13 CI.

## 0.2 research-grade development scope

### Definition of done

- [ ] QUBO-to-Ising and Ising-to-QUBO transformations preserve objective values with explicit constant offsets.
- [ ] Canonical problem builders cover weighted MaxCut, number partitioning, exact-cardinality penalties, and integer knapsack with binary slack variables.
- [ ] QAOA supports reproducible finite-shot measurement sampling from the exact statevector probability distribution.
- [ ] A benchmark runner compares repeated seeded classical runs and optional QAOA runs against exact references when size permits.
- [ ] CLI exposes model validation, solve, QAOA measurement sampling, and experiment benchmarking.
- [ ] Tests cover conversion identities, known combinatorial optima, constraints, shot counts, reproducibility, benchmark gaps, CLI behavior, and invalid inputs.
- [ ] README, architecture, methodology, examples, and changelog explain advanced formulations and research limitations.
- [ ] Final GitHub Actions checks pass for Python 3.10–3.13.

### Milestones

1. Preserve 0.1.x stable state on a dedicated backup branch.
2. Implement model transformations and combinatorial formulation builders.
3. Implement finite-shot sampling and reproducible experiment benchmarking.
4. Extend CLI and examples for advanced experiments.
5. Add property-style and integration regression tests.
6. Update documentation and run clean-checkout CI.

### Research integrity and limits

- All optimizers minimize the existing QUBO convention.
- QUBO/Ising transformations carry explicit constant offsets because QUBO currently has no constant-term field.
- Penalty formulations document omitted constants and the assumptions required for penalty dominance.
- Knapsack requires non-negative integer weights/capacity and non-negative finite values; the default penalty exceeds the sum of item values.
- Shot sampling is sampled from a classical statevector. It is not a noisy-device model or hardware execution.
- Benchmark elapsed times are measured observations, not performance claims; machine, Python version, seed, and configuration must be recorded.
- No external runtime dependencies, hosted service, secrets, license changes, or paid infrastructure are introduced.

## Prior release verification

- Stable 0.1.x main commit: `5f75d8f0af82499c2229d2187025ecb2dd509dda`
- Backup branch created for this development cycle: `backup-before-advanced-0-2`.
- Baseline CI run 51500470762 passed Python 3.10–3.13.
