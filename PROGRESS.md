# QCORE progress

## Current status

**In progress — core implementation and repository hardening.**

## Completed

- Verified the connected GitHub identity is the repository owner and has push/admin permissions.
- Confirmed default branch is main; it is not protected and has no rulesets.
- Created backup-before-agent branch at the original commit 91ef5159be55318eccfc389f5c28dd88edb5f289.
- Inspected the complete tracked tree, README, Python entry point, requirements, ignore rules, test file, commit history, issues, pull requests, releases, and Actions runs.
- Recorded the baseline: two commits; initialization-only application; one placeholder test; no dependencies, CI workflows, issues, pull requests, or releases.
- Added a delivery plan and definition-of-done checklist in PLAN.md.

## Baseline limitations

- The connected GitHub integration can inspect and commit files but does not expose a local shell, clone, package installer, Python interpreter, or deployment runtime. Baseline execution and a fresh local clone cannot be truthfully reported as performed here.
- The integration supports branch creation and fast-forward ref updates, but not Git tag-object creation. The pre-change state is preserved on backup-before-agent; no tag is claimed.
- There is no existing hosting or deployment configuration. QCORE is a Python CLI/library, so no live URL is applicable.

## Decisions

- Keep the application as a Python research library/CLI; no unrelated frontend.
- Use only the Python standard library at runtime.
- Explicitly label the statevector QAOA implementation as an educational small-instance simulator, not quantum hardware execution or evidence of quantum advantage.
- Keep stochastic optimization reproducible with explicit seeds.
- Avoid adding an empty or unused env example file; there are no environment variables or credentials.

## Pending

- [ ] Implement QUBO model, exact solver, simulated annealing, QAOA statevector simulator, and parameter search.
- [ ] Add CLI, package metadata, example problem, and meaningful test coverage.
- [ ] Add CI for linting, testing, and package build.
- [ ] Complete README and algorithm/architecture/methodology docs; add changelog and security guidance.
- [ ] Review all changes for secrets and consistency; verify committed files and Actions status.
- [ ] Mark each definition-of-done item based only on evidence available.

## Next steps

Continue with the core package, then developer experience and CI, followed by documentation and final remote verification.