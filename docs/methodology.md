# Algorithm and experiment methodology

## QUBO formulation

QCORE minimizes

\[
E(x)=\sum_i a_i x_i+\sum_{i<j}b_{ij}x_ix_j,\quad x_i\in\{0,1\}.
\]

The implementation stores the variable ordering and canonical coefficients. All solvers evaluate the same objective function, which makes objective values directly comparable across methods.

## Exact reference

The exhaustive solver enumerates all 2^n assignments and returns the lowest-energy bitstring. It is the global optimum for the encoded model, subject only to normal floating-point arithmetic. The solver uses a configurable maximum variable count to avoid accidental exponential workloads.

## Simulated annealing

Each iteration proposes flipping one uniformly selected bit. For a proposed change ΔE, non-increasing moves are accepted; increasing moves are accepted with probability exp(-ΔE/T). Temperature decreases geometrically from the starting temperature to the ending temperature. A local flip-delta calculation avoids rebuilding the complete objective for each proposal. The random seed and schedule are returned as result metadata.

Simulated annealing is a heuristic. A good result is not a proof of global optimality. For small instances, compare it with exact enumeration.

## QAOA simulator

The statevector simulator starts in the uniform superposition and repeats p QAOA layers:

\[
|\psi(\boldsymbol{\gamma},\boldsymbol{\beta})\rangle =
\prod_{k=1}^{p} e^{-i\beta_k\sum_j X_j}e^{-i\gamma_k H_C}|+\rangle^{\otimes n},
\]

where the diagonal cost Hamiltonian uses the QUBO objective. The simulator applies cost phases to each basis state and applies the X mixer as independent single-qubit rotations. It reports the probability distribution's expected QUBO energy and the leading bitstrings.

This is exact classical statevector simulation for the modeled circuit, subject to floating-point precision. It is not quantum hardware execution, does not model hardware noise, and does not imply quantum speedup. The statevector requires O(2^n) complex amplitudes.

## Parameter search

The included helper samples parameter vectors using a seeded pseudo-random generator and then refines the best candidate using coordinate perturbations. This makes runs repeatable and provides a baseline for comparing more advanced optimizers. The search is not exhaustive and does not guarantee globally optimal angles.

## Reporting recommendations

For each experiment, retain:

- The exact QUBO JSON document and its content hash.
- The QCORE revision and Python version.
- Solver, solver parameters, random seed, and configured size limits.
- Objective energy, returned assignment, and evaluation count.
- For QAOA, circuit depth, angles, expected energy, and output probability distribution.
- The exact optimum whenever instance size permits, plus any gap between a heuristic result and the optimum.

Do not compare raw runtime across different hardware or Python versions without recording the environment. Do not report the simulated statevector as a physical measurement.
