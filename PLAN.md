# QCORE delivery plan

## Purpose

QCORE is a reproducible research environment for small-to-medium quadratic unconstrained binary optimization (QUBO) experiments. It provides a transparent classical baseline and an educational, exact statevector implementation of the Quantum Approximate Optimization Algorithm (QAOA). It is a research toolkit, not a claim of quantum advantage or a production quantum-hardware runtime.

## Definition of done

- [x] A validated, documented QUBO model supports named binary variables and finite linear/quadratic coefficients.
- [x] Exact enumeration provides a deterministic ground-truth baseline with a configurable size guard.
- [x] Simulated annealing provides a seeded classical heuristic and reproducible result metadata.
- [x] A statevector QAOA simulator validates inputs, preserves state normalization, computes expected energy, and exposes the output distribution.
- [x] A deterministic QAOA parameter-search baseline is available for small instances.
- [x] A command-line interface accepts documented JSON problem instances and emits machine-readable JSON.
- [x] Unit and CLI tests cover normal cases, edge cases, validation failures, and reproducibility.
- [x] Packaging, dependency declarations, CI, and repository hygiene are configured.
- [x] README, architecture and methodology documentation, changelog, and progress tracking describe actual behavior and limitations.
- [x] CI passes on the supported Python matrix and a clean checkout/install/build/test workflow is documented.

## Prioritized milestones

1. **Preserve and baseline** — completed. Verified repository ownership and permissions, inspected the starting repository, and created a backup branch.
2. **Core model and solvers** — completed. Implemented the validated QUBO model, exact solver, seeded simulated annealing, QAOA statevector simulator, and parameter search.
3. **Developer experience** — completed. Added package metadata, CLI, example problem, and automated tests.
4. **Quality and automation** — completed. Added Python 3.10–3.13 lint/test/build/CLI CI and fixed the lint issue detected by the initial workflow runs.
5. **Documentation and verification** — completed. Updated README, architecture, methodology, security, changelog, plan, and progress; verified local tests and final remote CI.

## Decisions and constraints

- Use Python 3.10+ and the standard library for runtime code. This keeps the baseline install lightweight and makes numerical conventions auditable.
- Use named variables and a canonical QUBO convention: minimize the sum of each supplied coefficient multiplied by the product of its one or two binary variables.
- Make exact enumeration deliberately size-limited; the QAOA statevector simulator is exponential in variable count and is explicitly intended for small research instances.
- Keep stochastic methods seeded and report solver settings in result metadata.
- Do not claim quantum advantage, hardware execution, benchmark performance, or scientific results not produced by this repository.
- Do not add a hosted UI or deployment target: the repository defines a Python research library/CLI, and no hosting configuration or service credentials exist.
- No runtime environment variables or secrets are needed; therefore an .env.example file would be misleading and is intentionally not introduced.
- No license is added or changed.

## Final verification record

- Repository: `ATULPANDEYIITR/QCORE_Quantum_Classical_Optimization_Research_Environment`
- Target branch: `main`
- Starting commit: `91ef5159be55318eccfc389f5c28dd88edb5f289`
- Backup branch: `backup-before-agent`, verified at the starting commit above.
- Final implementation commit at verification: `4689ef83e0319d3558557263ca0ff9c188ed0975`.
- Local environment: Python 3.13.5 and pytest 9.0.2; 17 tests passed, compileall passed, CLI validation and exact/annealing/QAOA smoke tests passed, and QAOA probabilities summed to 1.0.
- Packaging: wheel built with the setuptools backend and installed into an isolated target directory; installed CLI validation passed.
- Clean checkout: GitHub Actions used actions/checkout and installed/build/tested the committed source in fresh runners.
- Final CI run: `51500232963`, conclusion `success`; all four Python jobs (3.10, 3.11, 3.12, 3.13) passed dependency installation, Ruff lint, pytest, distribution build, and CLI smoke test.
- Security hygiene: a repository source scan found no common GitHub token, cloud access key, private-key, or literal API-key patterns. This scan is not a substitute for GitHub's historical secret scanning.
- Backup tag and release: the available GitHub integration does not expose Git tag-object or release-creation operations. The backup branch preserves the original state; no tag or release is claimed.
- Deployment: no live URL is applicable because this deliverable is a local Python library/CLI, not a hosted service.
- .env.example: intentionally omitted because the application has no environment variables, secrets, or service configuration.
