# Architecture

## Design goals

QCORE keeps the optimization model independent of the solving strategy. A single validated QUBO representation feeds the exact solver, simulated annealing, and QAOA statevector implementation. Runtime code uses the Python standard library so objective conventions and simulation steps remain inspectable without an opaque numerical dependency.

## Data flow

1. The CLI reads a UTF-8 JSON problem document.
2. QUBO.from_dict validates variable names, term arity, declared references, coefficient types, and finite values.
3. The selected solver consumes the same model and returns a serializable result.
4. The CLI writes indented JSON to standard output or an error to standard error.

## Objective convention

A single-variable term is represented by (x_i, x_i) and a pairwise term by (x_i, x_j). Each canonical term contributes c_ij * x_i * x_j to the minimized objective. Variable order is stable and controls the public bitstring representation. Reversed pairs are normalized, repeated terms are summed, and zero coefficients are removed.

## Solver boundaries

- Exact enumeration visits every bitstring in deterministic lexicographic order and is the reference baseline for small models.
- Simulated annealing uses an exact local flip delta, a geometric temperature schedule, and a seeded pseudo-random generator.
- QAOA initializes a uniform statevector, applies diagonal cost phases, and applies the product-form X mixer. The statevector is simulated classically and reports expected energy plus leading basis-state probabilities.

The QAOA parameter search uses reproducible random candidates followed by local coordinate refinement. It is a transparent heuristic and carries no global-optimality guarantee.

## Complexity and safety limits

For n variables and m terms, exact enumeration is exponential in n and evaluates the objective for each of 2^n states. Simulated annealing performs a fixed number of local moves; each current implementation computes a flip delta by scanning the model terms. QAOA stores 2^n complex amplitudes and applies n mixer operations per layer, so memory and compute grow exponentially. The exact and statevector size guards are intentional safeguards and can be changed by callers after evaluating resource limits.

## Extension points

Future research adapters may add external quantum SDKs, hardware backends, richer classical optimizers, benchmark datasets, and experiment tracking. Such adapters should preserve the QUBO convention, report backend and seed metadata, and keep hardware execution distinct from the local statevector simulator.
