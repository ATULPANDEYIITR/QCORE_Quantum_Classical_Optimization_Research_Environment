# QCORE development plan

## Current release

QCORE 0.2.0 expands the 0.1.x QUBO/QAOA baseline into a research toolkit with combinatorial problem encoders, QUBO/Ising conversion, finite-shot statevector sampling, and repeated solver experiments.

## 0.2 definition of done

- [x] Preserve the stable 0.1.x state on a dedicated backup branch.
- [x] Implement QUBO-to-Ising and Ising-to-QUBO transformations with explicit constant offsets.
- [x] Add weighted MaxCut, number partitioning, exact-cardinality penalties, and integer knapsack with binary slack variables.
- [x] Add reproducible finite-shot QAOA sampling with counts, empirical probabilities, sample energy, and theoretical expected energy.
- [x] Add repeated-seed benchmarking with optional QAOA runs, measured runtimes, exact references where feasible, and optimality-gap summaries.
- [x] Expose the advanced operations through the Python API and CLI.
- [x] Add regression tests for conversions, problem builders, sampling, benchmarking, and CLI paths.
- [x] Update README, architecture, methodology, changelog, and an end-to-end advanced workflow example.
- [ ] Confirm final Python 3.10–3.13 GitHub Actions run passes after the last source commit. The latest main run (#16) failed on Ruff lint errors before tests started; follow-up work is tracked on engineering/sparse-flips-and-safe-input.

## Delivered milestones

1. **Preserve stable baseline** — complete. Branch backup-before-advanced-0-2 points to the complete 0.1.x release commit.
2. **Mathematical model layer** — complete. Implemented Ising conversion and four problem formulation helpers.
3. **Experiment layer** — complete. Implemented finite-shot sampling and seeded multi-run benchmarking.
4. **Developer workflow** — complete. Added CLI subcommands convert, sample, and benchmark, plus a scripted advanced example.
5. **Documentation and CI** — documentation complete; final CI verification is queued.

## Research integrity and limits

- All optimizers minimize the existing QUBO convention.
- QUBO/Ising transformations carry explicit constant offsets because QUBO has no constant-term field.
- Number partitioning and cardinality penalties omit additive constants; docs state how to restore them.
- Knapsack uses non-negative integer weights/capacity and non-negative finite values. The default penalty exceeds total item value and dominates a unit integer-weight violation under those assumptions.
- Custom cardinality penalties are not universally safe; callers must choose a value appropriate to their base objective.
- QAOA sampling is drawn from a classical statevector. It is not a noisy-device model or hardware execution.
- Benchmark times are measured observations, not general performance claims; seed, Python version, platform, and configuration are recorded.
- No external runtime dependencies, hosted service, secrets, paid infrastructure, or license changes are introduced.

## Verification record

- Stable 0.1.x baseline: commit `5f75d8f0af82499c2229d2187025ecb2dd509dda`.
- Stable 0.1.x backup: `backup-before-advanced-0-2`, verified at the stable commit above.
- Current 0.2 source commit: `660ca5214d030ec67f0f7b0d2b51ee21da08c6f8`.
- Current CI run: `51502839930`, triggered from the 0.2 source commit; GitHub reports the run as queued and has not assigned any matrix jobs yet.
- No test count or CI pass is claimed for 0.2 until the queued run completes.
