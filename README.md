# QCORE — Quantum-Classical Optimization Research Environment

QCORE is a reproducible Python research toolkit and local browser workbench for quadratic unconstrained binary optimization (QUBO). It provides classical baselines, combinatorial-problem encoders, exact QUBO/Ising conversion, a small-instance Quantum Approximate Optimization Algorithm (QAOA) statevector simulator, finite-shot sampling, repeatable solver experiments, a versioned API, and a persistent experiment library.

> **Research scope:** QAOA is simulated classically with a statevector. QCORE does not submit circuits to quantum hardware, model physical noise, or claim quantum advantage. Statevector memory grows exponentially with the number of variables; use it only for small experiments.

## Capabilities

- Validated named-variable QUBO models with linear and pairwise coefficients.
- Exact enumeration for ground-truth results on small problems.
- Seeded simulated annealing with a geometric cooling schedule.
- QUBO-to-Ising and Ising-to-QUBO conversion with explicit constant offsets.
- Problem builders for weighted MaxCut, number partitioning, exact-cardinality penalties, and integer knapsack.
- Dependency-free QAOA statevector simulation and seeded parameter search.
- Reproducible finite-shot sampling from the QAOA statevector probability distribution.
- Multi-run solver benchmarking with measured runtimes and exact optimality gaps when feasible.
- JSON CLI, Python API, automated tests, and Python 3.10–3.13 GitHub Actions CI.
- Optional responsive browser workspace with model validation, solver execution, finite-shot sampling, benchmarking, Ising conversion, and archived experiment records.
- Versioned FastAPI endpoints, SQLite persistence, bearer-token protection for non-loopback binds, Docker image, and Docker Compose deployment.

## Requirements and installation

- Python 3.10 or newer.
- Core solver: no third-party runtime dependencies.
- Optional browser app: FastAPI and Uvicorn.
- Development dependencies: pytest, Ruff, build, and HTTPX.

    git clone https://github.com/ATULPANDEYIITR/QCORE_Quantum_Classical_Optimization_Research_Environment.git
    cd QCORE_Quantum_Classical_Optimization_Research_Environment
    python -m venv .venv

Activate the environment:

    # Windows PowerShell
    .\.venv\Scripts\Activate.ps1

    # macOS / Linux
    source .venv/bin/activate

Install the package and developer tools:

    python -m pip install --upgrade pip
    python -m pip install -e ".[dev,app]"

## Quick start

Validate the included triangle MaxCut QUBO:

    qcore validate examples/triangle_maxcut.json

Find its exact minimum:

    qcore solve examples/triangle_maxcut.json --algorithm exact

Run seeded simulated annealing:

    qcore solve examples/triangle_maxcut.json --algorithm anneal --iterations 10000 --seed 7

Optimize QAOA angles with the built-in parameter search:

    qcore solve examples/triangle_maxcut.json --algorithm qaoa --depth 1 --search-steps 64 --seed 7

Convert a QUBO file to an equivalent Ising representation:

    qcore convert examples/triangle_maxcut.json --format ising

Sample 1,000 measurements from an explicitly supplied QAOA parameter vector:

    qcore sample examples/triangle_maxcut.json --gammas 0.4 --betas 0.2 --shots 1000 --seed 7

Run repeated annealing experiments and include a small-instance exact reference:

    qcore benchmark examples/triangle_maxcut.json --repeats 5 --iterations 10000 --seed 7

Include QAOA parameter search in the benchmark:

    qcore benchmark examples/triangle_maxcut.json --repeats 3 --iterations 5000 --include-qaoa --depth 1 --search-steps 32

Run the end-to-end advanced research example:

    python examples/advanced_experiments.py

Launch the browser research workbench:

    qcore serve

Open http://127.0.0.1:8000. The browser app is optional and the default server binds only to loopback. On Windows with Docker Desktop, run ``.\scripts\deploy.ps1`` in PowerShell to generate a private token, build/start the container, verify health, and open the app. Run ``.\scripts\backup.ps1`` to create a consistent SQLite backup with a SHA-256 checksum. See docs/app-user-guide.md and docs/deployment.md.

Successful CLI commands print JSON to standard output. Invalid files, malformed models, and invalid solver settings produce an explanatory message on standard error and a non-zero exit code.

## QUBO model and JSON format

QCORE minimizes

\[
E(x)=\sum_i a_i x_i+\sum_{i<j}b_{ij}x_ix_j,\qquad x_i\in\{0,1\}.
\]

A problem document has exactly two top-level keys: variables and terms. Each term has one variable (linear) or two distinct variables (quadratic), plus a finite real coefficient.

    {
      "variables": ["x0", "x1"],
      "terms": [
        {"variables": ["x0"], "coefficient": -1.0},
        {"variables": ["x1"], "coefficient": -1.0},
        {"variables": ["x0", "x1"], "coefficient": 2.0}
      ]
    }

The variable order defines bitstring order and assignment output order. Reversed pair terms are canonicalized, duplicate coefficients are summed, and zero-valued combined terms are omitted. Unknown variables, duplicate variable names, duplicate JSON object keys, malformed terms, non-finite coefficients, incomplete assignments, invalid UTF-8, non-standard NaN/Infinity tokens, and JSON files larger than 5 MiB are rejected. Input files are read through a bounded 5 MiB read before parsing.

## Advanced formulation builders

All builders return the same QUBO model consumed by the existing solvers.

### Weighted MaxCut

    from qcore import max_cut_qubo, solve_exact

    cut = max_cut_qubo(
        [("a", "b", 1.0), ("b", "c", 2.0), ("a", "c", 1.5)],
        nodes=("a", "b", "c"),
    )
    result = solve_exact(cut)

The builder minimizes the negative weighted cut. Edge weights must be finite and non-negative. Self-loops are rejected. Isolated vertices can be declared through nodes.

### Number partitioning

    from qcore import number_partitioning_qubo

    partition = number_partitioning_qubo([1, 2, 3, 7])

The builder minimizes the squared difference between the two group sums. Its QUBO omits the additive constant total(numbers) squared divided by four, which does not affect the minimizing partition. Add that constant back when reconstructing the unshifted squared-difference objective.

### Exact-cardinality penalty

    from qcore import QUBO, add_cardinality_penalty

    base = QUBO(
        ("a", "b", "c"),
        {("a", "a"): -8, ("b", "b"): -5, ("c", "c"): -2},
    )
    exactly_one = add_cardinality_penalty(base, target=1, penalty=20)

The penalty is positive and finite. The caller must choose a coefficient large enough relative to the base objective's range to enforce the intended constraint. The additive constant penalty times target squared is omitted; the optimizer's minimizing assignment is unchanged.

### Integer 0/1 knapsack

    from qcore import knapsack_qubo, solve_exact

    knapsack = knapsack_qubo(
        weights={"book": 2, "lamp": 3, "chair": 4},
        values={"book": 3, "lamp": 4, "chair": 5},
        capacity=5,
    )
    result = solve_exact(knapsack)

Weights and capacity must be non-negative integers; values must be finite and non-negative. Item variables keep the item names. Binary slack variables are named "__qcore_slack_0", "__qcore_slack_1", and so on. The default penalty is greater than the sum of item values, which dominates a unit integer-weight violation under these input assumptions. A user-supplied penalty must also exceed the sum of item values. The constant penalty times capacity squared is omitted from reported QUBO energy.

## QUBO and Ising conversion

QCORE uses the mapping

\[
s_i=1-2x_i,\qquad x_i\in\{0,1\},\quad s_i\in\{-1,+1\}.
\]

The Ising objective is represented as

\[
E(s)=c+\sum_i h_i s_i+\sum_{i<j}J_{ij}s_is_j.
\]

    from qcore import QUBO, qubo_to_ising, ising_to_qubo

    model = QUBO(("x", "y"), {("x", "x"): -1, ("y", "y"): 0.5, ("x", "y"): 2})
    ising = qubo_to_ising(model)
    restored, constant_offset = ising_to_qubo(ising)

The qubo_to_ising function preserves absolute energies. The ising_to_qubo function returns both a QUBO and an additive constant offset because the QUBO class intentionally has no constant-term field. The identity is ising.evaluate(spins) equals restored.evaluate(bits) plus constant_offset.

## QAOA simulation and sampling

The simulate_qaoa function evaluates the exact small-instance statevector for explicit gamma and beta angles. The optimize_qaoa function uses seeded random parameter search followed by coordinate refinement. This search is heuristic and does not guarantee globally optimal angles.

The sample_qaoa_measurements function draws seeded finite-shot bitstrings from the statevector distribution. It reports counts, empirical frequencies, sample mean energy, theoretical expected energy, and best observed assignment. This sampling is still classical: it does not represent device noise, readout error, or hardware measurements.

The statevector stores \(2^n\) complex amplitudes. The QAOA optimizer defaults to 14 qubits; the simulator defaults to 16 qubits. These are safety limits, not runtime guarantees.

## Reproducible experiment benchmarking

The benchmark_solvers function runs simulated annealing across consecutive seeds and can optionally include QAOA parameter searches. If the model is within the configured exact limit, it computes an exhaustive reference and reports optimality gaps and exact-success rates.

Benchmark output records each seed, objective kind, energy, evaluation count, measured elapsed time, Python version, and platform. Annealing reports a best-assignment energy; QAOA reports expected energy. Runtimes are machine-specific observations, not portable performance claims. Repeat experiments on the same environment, retain the full problem and configuration, and avoid interpreting a small timing difference as a general speedup.

The default benchmark exact-reference limit is 18 variables, capped at 22 by the API. The benchmark QAOA limit defaults to 12 qubits and is capped at 16.

## Python API

    from qcore import (
        QUBO,
        benchmark_solvers,
        optimize_qaoa,
        sample_qaoa_measurements,
        solve_exact,
        solve_simulated_annealing,
    )

    problem = QUBO(
        variables=("a", "b"),
        terms={("a", "a"): -1.0, ("b", "b"): -1.0, ("a", "b"): 2.0},
    )

    exact = solve_exact(problem)
    annealed = solve_simulated_annealing(problem, iterations=5000, seed=17)
    qaoa = optimize_qaoa(problem, depth=1, search_steps=32, seed=17)
    samples = sample_qaoa_measurements(problem, qaoa.gammas, qaoa.betas, shots=1000, seed=17)
    benchmark = benchmark_solvers(problem, repeats=3, seed=17, include_qaoa=True)

    print(exact.to_dict())
    print(annealed.to_dict())
    print(qaoa.to_dict())
    print(samples.to_dict())
    print(benchmark)

## Development and verification

    ruff check src tests
    pytest
    python -m build

The GitHub Actions workflow runs linting, tests, package builds, and CLI smoke tests on Python 3.10, 3.11, 3.12, and 3.13.

## Browser application and API

The optional QCORE Research Workbench provides a responsive browser interface for defining QUBO models, validating inputs, running exact/annealing/QAOA optimization, sampling finite-shot QAOA distributions, benchmarking, converting to Ising, and browsing persisted experiments. Every solver and sampling run is automatically archived in SQLite with its canonical problem, SHA-256 fingerprint, parameters, full result, runtime, and environment versions.

Install the optional application with `python -m pip install -e ".[app]"` and start it with `qcore serve`. The default bind is `127.0.0.1`. Non-loopback binds are refused unless `QCORE_API_TOKEN` contains a random token of at least 32 characters. API documentation is available at `/api/docs`; endpoint details are in docs/api.md.

The Docker deployment publishes only to host loopback by default and persists records in a named volume. See docs/deployment.md and docs/security.md. QCORE does not provide a hosted public endpoint, user accounts, role-based access control, or a multi-tenant service in this release.

## Architecture

- src/qcore/model.py — validated QUBO representation and objective evaluation.
- src/qcore/problems.py — combinatorial QUBO formulation builders.
- src/qcore/ising.py — QUBO/Ising conversions and offsets.
- src/qcore/exact.py — deterministic exhaustive baseline.
- src/qcore/annealing.py — seeded classical heuristic.
- src/qcore/qaoa.py — statevector simulation and parameter search.
- src/qcore/sampling.py — finite-shot classical sampling.
- src/qcore/benchmark.py — repeated solver experiments and summaries.
- src/qcore/cli.py — JSON-oriented command-line interface and `serve` command.
- src/qcore/webapp/app.py — versioned API and browser-workbench application factory.
- src/qcore/webapp/database.py — SQLite experiment registry.
- src/qcore/webapp/static/ — responsive browser interface.
- tests/ — model, formulation, solver, sampling, benchmark, CLI, API, persistence, and authorization regression coverage.

## Troubleshooting

- qcore is not found: activate the virtual environment and run python -m pip install -e ".[dev,app]"; alternatively use python -m qcore.
- Invalid JSON or model error: check that the input is UTF-8 JSON with exactly variables and terms, and that each term refers to declared variables.
- Exact solver size error: exact enumeration is exponential. Use simulated annealing or reduce the model.
- QAOA statevector size error: reduce the variable count or use a classical solver.
- Knapsack penalty error: the penalty must exceed the sum of item values. Use non-negative integer weights and capacity.
- Different stochastic results: pass the same integer seed and solver configuration. Wall-clock timings remain variable.

## Research integrity

Record the exact QUBO document, content hash, QCORE revision, Python version, solver, parameters, random seed, size limits, and all raw results. Compare heuristic solutions with exact optima whenever feasible. Distinguish best observed assignment energies from expected QAOA energies. Do not report local statevector samples as physical device measurements or evidence of quantum speedup.

See docs/app-user-guide.md, docs/api.md, docs/deployment.md, docs/security.md, CHANGELOG.md, PLAN.md, PROGRESS.md, and SECURITY.md.
