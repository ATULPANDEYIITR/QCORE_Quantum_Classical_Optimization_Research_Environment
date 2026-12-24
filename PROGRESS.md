# QCORE progress

## Current status

**Implementation complete; final CI verification in progress.**

## Completed

- Verified repository ownership and push/admin access for the connected GitHub account.
- Confirmed default branch main is unprotected and has no repository rulesets.
- Preserved the starting state on branch backup-before-agent at commit 91ef5159be55318eccfc389f5c28dd88edb5f289.
- Inspected all starting files, the complete Git tree, README, Python entry point, requirements, tests, ignore rules, commit history, issues, pull requests, releases, and Actions configuration/runs.
- Added PLAN.md with prioritized milestones, decisions, and definition-of-done checklist.
- Implemented validated QUBO modelling, deterministic exact enumeration, seeded simulated annealing, a pure-Python QAOA statevector simulator, seeded parameter search, and a JSON CLI.
- Added model, solver, and CLI test coverage; removed the placeholder assert-True test.
- Added Python package metadata, development tooling, and GitHub Actions CI for Python 3.10–3.13.
- Added the triangle MaxCut example, full README, architecture and methodology notes, changelog, and security policy.
- Local verification with Python 3.13.5 and pytest 9.0.2: **17 tests passed**; compileall passed; CLI validation and all three solver smoke tests passed.
- Built a wheel using the configured setuptools build backend, installed it into a clean target directory, and passed the installed CLI smoke test.
- Inspected the first Actions failure and fixed the reported Ruff import-order findings without disabling lint checks. A subsequent CI run is being inspected now.

## Baseline and execution limitations

- The starting repository contained only an initialization print statement, an empty requirements file, and one placeholder test.
- The container has a working local shell and Python runtime, but DNS resolution for github.com and the package index fails. Therefore a normal local Git clone and external pip installation are unavailable. Source files were assembled in an isolated local workspace and tested there; GitHub Actions performs a clean checkout of the committed repository.
- Ruff and the build frontend are not locally installed because the package index cannot be reached. Ruff and build are installed by GitHub Actions.
- The GitHub integration supports branch creation and fast-forward ref updates but does not expose Git tag-object or release creation. The original state is preserved on backup-before-agent; no backup tag or release is claimed.
- QCORE is a Python library/CLI and has no web service or hosting configuration. No live deployment URL is applicable.

## Decisions

- Keep QCORE as a research library/CLI; no unrelated frontend.
- Use only the Python standard library at runtime.
- Treat QAOA as classical statevector simulation, not quantum hardware execution or evidence of quantum advantage.
- Keep stochastic algorithms seeded and include solver configuration in result metadata.
- Do not add an empty .env.example file: the application has no environment variables, credentials, or service configuration.
- Do not add or change a license.

## Remaining checks

- [ ] Confirm the current GitHub Actions run passes on Python 3.10, 3.11, 3.12, and 3.13.
- [ ] Complete final remote tree, branch, backup, and release/tag verification.
- [ ] Update PLAN.md definition-of-done checkboxes from verified evidence.
