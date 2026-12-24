# Algorithm and experiment methodology

## QUBO formulation

QCORE minimizes

\[
E(x)=\sum_i a_i x_i+\sum_{i<j}b_{ij}x_ix_j,\quad x_i\in\{0,1\}.
\]

All solvers evaluate the same canonical model, so objective values are comparable when the same encoded energy convention is used.

## Combinatorial formulations

### Weighted MaxCut

For non-negative edge weights, the cut indicator for edge (i,j) is x_i + x_j - 2*x_i*x_j. The builder negates this contribution because QCORE minimizes. This sign convention means the optimal MaxCut assignment has the most negative QUBO energy.

### Number partitioning

Let S be the sum of the input numbers and T the sum assigned to the selected group. The builder encodes T^2 - S*T, equal to (T-S/2)^2 - S^2/4. It therefore has the same minimizing partitions as squared partition imbalance; add S^2/4 to recover the non-negative squared imbalance.

### Exact cardinality

For a selected variable subset and target k, the builder adds lambda*(sum(x)-k)^2. The constant lambda*k^2 is omitted, shifting all energies by the same amount. The caller must choose lambda large enough to dominate changes in the base objective that could otherwise reward a constraint violation. There is no universal safe penalty for arbitrary base coefficients.

### Integer knapsack

The builder encodes -sum(value_i*x_i) + A*(sum(weight_i*x_i)+slack-capacity)^2. Slack bits are binary powers of two. Weights and capacity are non-negative integers, so any infeasible assignment has an integer residual with magnitude at least one. The default A is greater than the sum of item values; this is enough to prevent a positive-value infeasible subset from beating a feasible subset under the documented non-negative assumptions. The constant A*capacity^2 is omitted from the QUBO energy. Custom A must also exceed total value.

## QUBO/Ising conversion

QUBO bits map to Ising spins with s_i=1-2*x_i. For a QUBO linear coefficient a_i and pair coefficient b_ij:

\[
c=\frac12\sum_i a_i+\frac14\sum_{i<j}b_{ij},
\]
\[
h_i=-\frac12a_i-\frac14\sum_{j\ne i}b_{ij},\qquad
J_{ij}=\frac14b_{ij}.
\]

Then the Ising energy c + sum(h_i*s_i) + sum(J_ij*s_i*s_j) exactly equals the QUBO energy. The reverse conversion returns an explicit constant offset because QUBO models do not store constants.

## Exact reference

The exhaustive solver enumerates all 2^n assignments and returns the lowest-energy bitstring. It is the global optimum for the encoded model, subject to floating-point arithmetic. Use it as ground truth for small instances and check formulation constants before comparing absolute energies across equivalent representations.

## Simulated annealing

Each iteration flips one uniformly selected bit. A non-increasing move is accepted; an increasing move is accepted with probability exp(-delta_energy/T). Temperature decreases geometrically. The local flip delta avoids a full objective recomputation per proposal. The seed and schedule are included in result metadata.

Annealing is a heuristic and does not guarantee a global optimum.

## QAOA statevector simulation

The simulator starts in the uniform superposition and repeats p layers:

\[
|\psi(\gamma,\beta)\rangle =
\prod_{k=1}^{p} e^{-i\beta_k\sum_j X_j}e^{-i\gamma_k H_C}|+\rangle^{\otimes n}.
\]

The diagonal cost Hamiltonian uses the QUBO objective. The simulator applies exact classical cost phases and product-form X-mixer rotations. Its expected energy is the probability-weighted average QUBO energy.

This is a classical statevector calculation, subject to floating-point precision. It is not quantum hardware execution, does not model noise, and does not imply quantum speedup. Memory is O(2^n).

## Finite-shot sampling

The sampler draws bitstrings from the exact statevector probability distribution using a standard-library pseudo-random generator and an explicit seed. Counts sum to the requested shot total. It reports empirical frequencies, sample mean energy, theoretical expected energy, and the best observed bitstring.

Finite-shot variance is expected. Repeated seeds make the sampling repeatable, but the results are not physical device measurements. No readout errors, decoherence, gate errors, or hardware calibration are modeled.

## Parameter search

The included optimizer samples parameter vectors using a seeded pseudo-random generator and refines the best candidate using coordinate perturbations. It is a heuristic baseline, not an exhaustive parameter optimizer and not a guarantee of globally optimal angles.

## Benchmark protocol and reporting

The benchmark runner performs repeated simulated annealing runs with consecutive seeds. It optionally adds QAOA parameter-search runs. For small instances it computes an exact reference; otherwise gaps are omitted rather than estimated.

For each experiment, retain:

- Exact QUBO JSON and its content hash.
- QCORE revision, Python version, operating system, and hardware description when available.
- Solver name, algorithm settings, seeds, and configured size limits.
- Every raw result, objective energy, bitstring, evaluation count, and runtime.
- Exact reference and objective gap where feasible.
- For QAOA: circuit depth, angles, expected energy, probability distribution or sampled counts, and shot count.

Annealing's best-assignment energy and QAOA's expected energy are different metrics. Compare them with care. Runtime values are machine-specific observations; do not present them as generalized speedups without a controlled benchmark protocol.
