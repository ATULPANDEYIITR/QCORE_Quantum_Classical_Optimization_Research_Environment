# QCORE — Quantum-Classical Optimization Research Environment

QCORE is a reproducible Python research toolkit for quadratic unconstrained binary optimization (QUBO). It offers a transparent exact baseline, a seeded simulated-annealing heuristic, and a small-instance Quantum Approximate Optimization Algorithm (QAOA) statevector simulator. The same named-variable problem format is used across all solvers so results can be compared consistently.

> **Research scope:** QAOA is simulated classically with a statevector. QCORE does not submit circuits to quantum hardware and does not claim quantum advantage. Statevector memory grows exponentially with the number of variables; use the QAOA simulator only for small experiments.

## Capabilities

- Validated named-variable QUBO models with linear and pairwise coefficients.
- Exact enumeration for ground-truth results on small problems, with a configurable variable limit.
- Seeded simulated annealing with a geometric cooling schedule and single-bit-flip moves.
- A dependency-free statevector QAOA simulator with expected-energy evaluation and leading bitstring probabilities.
- Seeded random parameter search followed by coordinate refinement for a reproducible QAOA baseline.
- A command-line interface that accepts JSON and emits machine-readable JSON.
- Automated tests and a Python 3.10–3.13 GitHub Actions quality matrix.

## Requirements

- Python 3.10 or newer.
- No runtime third-party dependencies. Development dependencies are pytest, Ruff, and build.

## Installation

    git clone https://github.com/ATULPANDEYIITR/QCORE_Quantum_Classical_Optimization_Research_Environment.git
    cd QCORE_Quantum_Classical_Optimization_Research_Environment
    python -m venv .venv

Activate the environment:

    # Windows PowerShell
    .\.venv\Scripts\Activate.ps1

    # macOS / Linux
    source .venv/bin/activate

Install the package and development tools:

    python -m pip install --upgrade pip
    python -m pip install -e ".[dev]"

## Quick start

Validate the included triangle MaxCut QUBO:

    qcore validate examples/triangle_maxcut.json

Find its exact minimum:

    qcore solve examples/triangle_maxcut.json --algorithm exact

Run reproducible simulated annealing:

    qcore solve examples/triangle_maxcut.json --algorithm anneal --iterations 10000 --seed 7

Search QAOA parameters and inspect the leading output states:

    qcore solve examples/triangle_maxcut.json --algorithm qaoa --depth 1 --search-steps 64 --seed 7

Every successful CLI command prints JSON to standard output. Invalid files, malformed models, and invalid solver settings produce an explanatory message on standard error and a non-zero exit code.

## Problem format

A problem document has exactly two top-level keys: variables and terms. Each term has one variable (a linear term) or two variables (a quadratic term) and a finite real coefficient.

    {
      "variables": ["x0", "x1", "x2"],
      "terms": [
        {"variables": ["x0"], "coefficient": -1.0},
        {"variables": ["x1"], "coefficient": -1.0},
        {"variables": ["x0", "x1"], "coefficient": 2.0}
      ]
    }

QCORE minimizes the objective

\[
E(x) = \sum_i a_i x_i + \sum_{i<j} b_{ij}x_ix_j, \qquad x_i\in\{0,1\}.
\]

The variable order in the JSON document defines the bitstring order and assignment output order. Reversed pair terms are canonicalized; duplicate coefficients are summed. Zero-valued combined terms are omitted. Missing variables, duplicate variable names, malformed terms, non-finite coefficients, and incomplete assignments are rejected. Input problem documents are limited to 5 MiB.

## Python API

    from qcore import QUBO, solve_exact, solve_simulated_annealing, optimize_qaoa

    problem = QUBO(
        variables=("a", "b"),
        terms={
            ("a", "a"): -1.0,
            ("b", "b"): -1.0,
            ("a", "b"): 2.0,
        },
    )

    exact = solve_exact(problem)
    annealed = solve_simulated_annealing(problem, iterations=5000, seed=17)
    qaoa = optimize_qaoa(problem, depth=1, search_steps=32, seed=17)

    print(exact.to_dict())
    print(annealed.to_dict())
    print(qaoa.to_dict())

Use QUBO.from_dict() and QUBO.to_dict() to load or serialize JSON-compatible model data. simulate_qaoa() accepts explicit gamma and beta angle sequences; optimize_qaoa() searches for low expected-energy parameters using a seeded heuristic.

## Algorithms and limits

| Method | Objective | Cost profile | Interpretation |
|---|---|---|---|
| Exact enumeration | Global minimum | Exponential in variables | Ground-truth baseline for small instances |
| Simulated annealing | Best assignment found | Iterations × model terms | Heuristic; no global-optimum guarantee |
| QAOA statevector | Expected energy and output distribution | Exponential statevector; proportional to depth and qubits | Classical simulation of a parameterized quantum circuit |

The exact solver defaults to a maximum of 22 variables. The QAOA parameter-search helper defaults to 14 qubits, and the simulator defaults to 16 qubits. These are safety limits, not performance guarantees. Raise them only after considering memory and runtime. The QAOA optimizer performs seeded random search and coordinate refinement; it does not guarantee globally optimal angles. See the architecture and methodology notes for conventions and caveats.

## Development and verification

    ruff check src tests main.py
    pytest
    python -m build

The GitHub Actions workflow runs linting, tests, package builds, and a CLI smoke test on Python 3.10, 3.11, 3.12, and 3.13. A clean environment can reproduce the project using the installation steps above.

## Configuration

QCORE has no required environment variables, external services, API keys, or database. Solver configuration is passed explicitly through Python arguments or CLI flags. No .env file is required.

## Architecture

- **src/qcore/model.py** — validated QUBO representation and objective evaluation.
- **src/qcore/exact.py** — deterministic exhaustive baseline.
- **src/qcore/annealing.py** — seeded classical heuristic.
- **src/qcore/qaoa.py** — statevector simulation and deterministic parameter search.
- **src/qcore/cli.py** — JSON-oriented command-line interface.
- **tests/** — model, solver, and CLI regression coverage.

## Deployment

QCORE is a Python package and command-line research tool. It has no web server, hosted frontend, or deployment target in this repository. Install it into an environment and run the qcore command locally or from an appropriately provisioned research job. No paid service is required.

## Troubleshooting

- **qcore is not found:** activate the virtual environment and run python -m pip install -e ".[dev]"; alternatively use python -m qcore.
- **Invalid JSON or model error:** check that the input is UTF-8 JSON with exactly variables and terms, that each term has one or two declared variable names, and that coefficients are finite numbers.
- **Exact solver size error:** exact enumeration is exponential. Use simulated annealing or reduce the instance for an exact baseline.
- **QAOA statevector size error:** reduce the variable count or use a classical solver. Statevector simulation scales exponentially in memory.
- **Different stochastic results:** pass the same integer seed and solver configuration. Reproducibility is deterministic for the same Python implementation and inputs; it is not a promise of cross-version floating-point identity.

## Research integrity

Record the problem document, solver name, solver configuration, seed, Python version, and QCORE revision with every experiment. Compare heuristic results with exact solutions whenever the instance is small enough. Do not interpret simulator output as quantum-hardware measurement or evidence of quantum speedup.

See CHANGELOG.md, PLAN.md, PROGRESS.md, and SECURITY.md.
