# Architecture

## Design goals

QCORE keeps the optimization model independent of the solving strategy. A single validated QUBO representation feeds classical solvers, statevector QAOA, sampling, and the benchmark runner. The core library uses the Python standard library. An optional FastAPI application layer provides a browser workbench and versioned API without coupling the solver modules to HTTP or persistence.

## Data flow

1. The CLI reads a UTF-8 JSON problem document.
2. The file reader performs a bounded 5 MiB read, strict UTF-8 decoding, duplicate-key rejection, and standard-JSON numeric-token validation. QUBO.from_dict then validates variable names, term arity, declared references, coefficient types, and finite values.
3. Problem builders can construct canonical QUBOs directly from graph, partition, cardinality, and knapsack inputs.
4. Optional Ising conversion maps bits to spins and carries the additive constant explicitly.
5. A solver or experiment runner consumes the model and returns serializable data.
6. The CLI writes JSON to standard output or an explanatory error to standard error.
7. The optional browser layer validates API requests, invokes the same solver functions, records full experiment inputs and outputs in SQLite, and serves packaged static assets.

## Objective convention

QCORE minimizes

\[
E(x)=\sum_i a_i x_i+\sum_{i<j}b_{ij}x_ix_j.
\]

A single-variable term uses the pair (x_i, x_i). A pairwise term uses two distinct variables. Variable order is stable and controls public bitstring representation. Reversed pairs are normalized, repeated terms are summed, and zero coefficients are removed.

## Problem formulation layer

- MaxCut minimizes the negative weighted cut objective.
- Number partitioning minimizes the squared distance of one group sum from half the total, with the additive constant omitted.
- Cardinality constraints add a quadratic penalty over a selected subset of named variables.
- Knapsack adds binary slack bits to represent unused integer capacity and minimizes negative value plus a squared capacity residual penalty.

Penalty constants are part of the mathematical model. Builders document their dominance assumptions and any omitted additive constants; callers must not interpret shifted QUBO energies as the original unshifted objective without restoring those constants.

## Ising representation

The mapping is s_i = 1 - 2*x_i. An Ising model stores named fields h_i, pair couplings J_ij, and a scalar offset. QUBO-to-Ising preserves absolute energies. Ising-to-QUBO returns a separate constant because the canonical QUBO model has no constant term.

## Solver boundaries

- Exact enumeration visits every bitstring in deterministic order and is the reference baseline for small models.
- Simulated annealing uses an exact local flip delta, a geometric temperature schedule, and a seeded pseudo-random generator. An immutable per-variable incidence index makes each flip delta proportional to that variable's incident terms rather than scanning the full model.
- QAOA initializes a uniform statevector, applies diagonal cost phases, and applies the product-form X mixer.
- Measurement sampling draws finite-shot bitstrings from the full statevector probability distribution using a seeded standard-library pseudo-random generator.
- Benchmarking runs repeated seeded solvers, records per-run metrics, and computes exact gaps only when an exact reference is feasible.

The QAOA statevector and its measurement sampler are classical simulations. Neither uses quantum hardware or a device noise model.

## Complexity and safeguards

For n variables and m terms, exact enumeration is exponential in n and evaluates every one of 2^n states. The QUBO incidence index requires O(n + m) additional storage; a local flip delta visits only the terms incident to the selected variable. Simulated annealing performs configured local moves. QAOA stores 2^n complex amplitudes and applies n mixer operations per layer. Sampling evaluates the full probability distribution and performs a bounded number of weighted draws. The exact and statevector limits are configurable safeguards, not performance guarantees.

## Experiment outputs

Benchmark output includes the QUBO size, exact reference when feasible, every run's seed, solver, energy, objective kind, evaluation count and elapsed time, plus summary statistics and environment metadata. Annealing reports its best returned assignment energy; QAOA reports expected energy. These metrics must not be conflated.

## Application layer

The optional web application is isolated under `qcore.webapp`. Pydantic request schemas enforce bounded solver parameters; the API calls the same public QCORE functions as the CLI. Blocking solver endpoints are synchronous FastAPI handlers and therefore run in FastAPI's worker thread pool. SQLite connections are opened per operation, WAL mode is enabled, and parameterized statements store immutable experiment snapshots. The browser uses same-origin requests and contains no third-party frontend runtime. The server binds to loopback by default; non-loopback binds require a shared bearer token. Docker Compose binds the published port to host loopback and persists the database in a named volume.

The experiment database is a single-instance SQLite store. The workbench is not a multi-tenant public service and does not provide user accounts, role-based access control, or distributed job orchestration.

## Extension points

Future work may add external quantum SDK adapters, hardware backends, noise models, richer classical optimizers, benchmark datasets, and managed experiment storage. Any backend should preserve the QUBO convention, record the exact circuit and backend, and distinguish physical measurements from local simulation.
