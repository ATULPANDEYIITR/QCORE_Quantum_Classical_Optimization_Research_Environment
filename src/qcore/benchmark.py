"""Reproducible multi-run benchmarking for QCORE solvers."""

from __future__ import annotations

import platform
import statistics
import sys
import time
from collections import defaultdict
from typing import Any

from .annealing import solve_simulated_annealing
from .errors import SolverConfigurationError
from .exact import solve_exact
from .model import QUBO
from .qaoa import optimize_qaoa


def benchmark_solvers(
    qubo: QUBO,
    *,
    repeats: int = 5,
    seed: int = 7,
    annealing_iterations: int = 10_000,
    include_qaoa: bool = False,
    qaoa_depth: int = 1,
    qaoa_search_steps: int = 32,
    max_exact_variables: int = 18,
    max_qubits: int = 12,
) -> dict[str, Any]:
    """Run repeated seeded solvers and compare them with an exact reference.

    Elapsed times are measured on the current machine and are not portable
    performance claims. QAOA's reported energy is an expected energy, while
    annealing's is the energy of its best returned assignment.
    """

    if isinstance(repeats, bool) or not isinstance(repeats, int) or not 1 <= repeats <= 100:
        raise SolverConfigurationError("repeats must be an integer between 1 and 100")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise SolverConfigurationError("seed must be an integer")
    if (
        isinstance(annealing_iterations, bool)
        or not isinstance(annealing_iterations, int)
        or not 1 <= annealing_iterations <= 10_000_000
    ):
        raise SolverConfigurationError("annealing_iterations must be between 1 and 10,000,000")
    if not isinstance(include_qaoa, bool):
        raise SolverConfigurationError("include_qaoa must be a boolean")
    if isinstance(qaoa_depth, bool) or not isinstance(qaoa_depth, int) or not 1 <= qaoa_depth <= 5:
        raise SolverConfigurationError("qaoa_depth must be an integer between 1 and 5")
    if (
        isinstance(qaoa_search_steps, bool)
        or not isinstance(qaoa_search_steps, int)
        or not 1 <= qaoa_search_steps <= 256
    ):
        raise SolverConfigurationError("qaoa_search_steps must be between 1 and 256")
    if (
        isinstance(max_exact_variables, bool)
        or not isinstance(max_exact_variables, int)
        or not 1 <= max_exact_variables <= 22
    ):
        raise SolverConfigurationError("max_exact_variables must be between 1 and 22")
    if isinstance(max_qubits, bool) or not isinstance(max_qubits, int) or not 1 <= max_qubits <= 16:
        raise SolverConfigurationError("max_qubits must be between 1 and 16")
    if include_qaoa and qubo.num_variables > max_qubits:
        raise SolverConfigurationError(
            f"QAOA benchmark limit is {max_qubits} qubits; model has {qubo.num_variables}"
        )

    reference: dict[str, Any] | None = None
    reference_elapsed: float | None = None
    if qubo.num_variables <= max_exact_variables:
        started = time.perf_counter()
        exact = solve_exact(qubo, max_variables=max_exact_variables)
        reference_elapsed = time.perf_counter() - started
        reference = exact.to_dict()

    runs: list[dict[str, Any]] = []
    for run_index in range(repeats):
        run_seed = seed + run_index
        started = time.perf_counter()
        annealed = solve_simulated_annealing(
            qubo, iterations=annealing_iterations, seed=run_seed
        )
        elapsed = time.perf_counter() - started
        gap = (
            annealed.energy - float(reference["energy"])
            if reference is not None
            else None
        )
        runs.append({
            "algorithm": "simulated_annealing",
            "objective_kind": "best_assignment_energy",
            "run_index": run_index,
            "seed": run_seed,
            "energy": annealed.energy,
            "bitstring": annealed.bitstring,
            "elapsed_seconds": elapsed,
            "evaluations": annealed.evaluations,
            "optimality_gap": gap,
        })

        if include_qaoa:
            started = time.perf_counter()
            qaoa = optimize_qaoa(
                qubo,
                depth=qaoa_depth,
                search_steps=qaoa_search_steps,
                seed=run_seed,
                max_qubits=max_qubits,
            )
            elapsed = time.perf_counter() - started
            expected_gap = (
                qaoa.expected_energy - float(reference["energy"])
                if reference is not None
                else None
            )
            runs.append({
                "algorithm": "qaoa_statevector",
                "objective_kind": "expected_energy",
                "run_index": run_index,
                "seed": run_seed,
                "energy": qaoa.expected_energy,
                "bitstring": None,
                "elapsed_seconds": elapsed,
                "evaluations": qaoa.evaluations,
                "optimality_gap": expected_gap,
                "parameters": {
                    "gammas": list(qaoa.gammas),
                    "betas": list(qaoa.betas),
                    "depth": qaoa.metadata["depth"],
                },
            })

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for run in runs:
        grouped[run["algorithm"]].append(run)

    summaries: dict[str, Any] = {}
    for algorithm, records in sorted(grouped.items()):
        energies = [float(record["energy"]) for record in records]
        durations = [float(record["elapsed_seconds"]) for record in records]
        gaps = [
            float(record["optimality_gap"])
            for record in records
            if record["optimality_gap"] is not None
        ]
        summary: dict[str, Any] = {
            "runs": len(records),
            "best_energy": min(energies),
            "mean_energy": statistics.mean(energies),
            "median_energy": statistics.median(energies),
            "population_stddev_energy": statistics.pstdev(energies),
            "mean_elapsed_seconds": statistics.mean(durations),
            "median_elapsed_seconds": statistics.median(durations),
        }
        if reference is not None:
            summary["mean_optimality_gap"] = statistics.mean(gaps)
            summary["exact_success_rate"] = sum(abs(gap) <= 1e-9 for gap in gaps) / len(gaps)
        else:
            summary["mean_optimality_gap"] = None
            summary["exact_success_rate"] = None
        summaries[algorithm] = summary

    return {
        "problem": {
            "num_variables": qubo.num_variables,
            "num_terms": len(qubo.terms),
            "variables": list(qubo.variables),
        },
        "reference": reference,
        "reference_elapsed_seconds": reference_elapsed,
        "runs": runs,
        "summary": summaries,
        "metadata": {
            "repeats": repeats,
            "base_seed": seed,
            "annealing_iterations": annealing_iterations,
            "include_qaoa": include_qaoa,
            "qaoa_depth": qaoa_depth if include_qaoa else None,
            "qaoa_search_steps": qaoa_search_steps if include_qaoa else None,
            "python_version": sys.version.split()[0],
            "platform": platform.platform(),
            "timings_are_machine_specific": True,
        },
    }
