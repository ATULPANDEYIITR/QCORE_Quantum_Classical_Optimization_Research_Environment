"""Exhaustive classical optimization for small QUBO instances."""

from __future__ import annotations

from .errors import SolverConfigurationError
from .model import QUBO
from .results import SolveResult


def solve_exact(qubo: QUBO, *, max_variables: int = 22) -> SolveResult:
    """Enumerate every assignment and return a deterministic global optimum.

    Exact enumeration requires O(2**n * m) work for n variables and m terms.
    The default size guard prevents accidental exponential workloads.
    """

    if isinstance(max_variables, bool) or not isinstance(max_variables, int) or max_variables < 1:
        raise SolverConfigurationError("max_variables must be a positive integer")
    if qubo.num_variables > max_variables:
        raise SolverConfigurationError(
            f"exact solver limit is {max_variables} variables; model has {qubo.num_variables}"
        )

    best_bits = ""
    best_energy = float("inf")
    evaluations = 0
    for state in range(1 << qubo.num_variables):
        bits = format(state, f"0{qubo.num_variables}b")
        energy = qubo.evaluate(bits)
        evaluations += 1
        if energy < best_energy:
            best_energy = energy
            best_bits = bits

    return SolveResult(
        algorithm="exact",
        bitstring=best_bits,
        assignment=qubo.assignment_from_bits(best_bits),
        energy=best_energy,
        evaluations=evaluations,
        metadata={"method": "exhaustive_enumeration", "max_variables": max_variables},
    )
