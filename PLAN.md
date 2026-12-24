# QCORE delivery plan

## Purpose

QCORE is a reproducible research environment for small-to-medium quadratic unconstrained binary optimization (QUBO) experiments. It provides a transparent classical baseline and an educational, exact statevector implementation of the Quantum Approximate Optimization Algorithm (QAOA). It is a research toolkit, not a claim of quantum advantage or a production quantum-hardware runtime.

## Definition of done

- [ ] A validated, documented QUBO model supports named binary variables and finite linear/quadratic coefficients.
- [ ] Exact enumeration provides a deterministic ground-truth baseline with a configurable size guard.
- [ ] Simulated annealing provides a seeded classical heuristic and reproducible result metadata.
- [ ] A statevector QAOA simulator validates inputs, preserves state normalization, computes expected energy, and exposes the output distribution.
- [ ] A deterministic QAOA parameter-search baseline is available for small instances.
- [ ] A command-line interface accepts documented JSON problem instances and emits machine-readable JSON.
- [ ] Unit and CLI tests cover normal cases, edge cases, validation failures, and reproducibility.
- [ ] Packaging, dependency declarations, CI, and repository hygiene are configured.
- [ ] README, architecture and methodology documentation, changelog, and progress tracking describe actual behavior and limitations.
- [ ] CI passes on the supported Python matrix and a clean install/build/test workflow is documented.

## Prioritized milestones

1. **Preserve and baseline** — retain the starting commit, inspect repository state, and record constraints.
2. **Core model and solvers** — implement validated QUBO representation, exact solver, simulated annealing, and QAOA statevector/search.
3. **Developer experience** — add package metadata, CLI, examples, and meaningful automated tests.
4. **Quality and automation** — add lint/test/build CI, input/error handling, and repository hygiene.
5. **Documentation and verification** — document setup, API, algorithms, limits, and reproducible workflows; verify repository state and CI.

## Decisions and constraints

- Use Python 3.10+ and the standard library for runtime code. This keeps the baseline install lightweight and makes numerical conventions auditable.
- Use named variables and a canonical QUBO convention: minimize the sum of each supplied coefficient multiplied by the product of its one or two binary variables.
- Make exact enumeration deliberately size-limited; the QAOA statevector simulator is exponential in variable count and is explicitly intended for small research instances.
- Keep stochastic methods seeded and report solver settings in result metadata.
- Do not claim quantum advantage, hardware execution, benchmark performance, or scientific results not produced by this repository.
- Do not add a hosted UI or deployment target: the repository currently defines a Python research library/CLI, and no hosting configuration or service credentials exist.
- No runtime environment variables or secrets are needed; therefore an env example file would be misleading and is intentionally not introduced.
- No license is added or changed.

## Verification record

- Repository: ATULPANDEYIITR/QCORE_Quantum_Classical_Optimization_Research_Environment
- Target branch: main
- Starting commit: 91ef5159be55318eccfc389f5c28dd88edb5f289
- Backup: backup-before-agent branch created from the starting commit. The available GitHub integration does not expose Git tag-object creation, so the requested backup-before-agent tag could not be created.
- Baseline inspection: no workflow files or CI runs; the only test is a placeholder assertion; runtime execution is unavailable in this session because no local clone/shell is exposed.